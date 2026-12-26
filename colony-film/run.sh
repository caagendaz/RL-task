#!/usr/bin/env bash
# Cell families in a growing colony. Needs the pt-base and pt-agent images and the ptproxy container from ../public-tasks.
#   ./run.sh build                       make the data and run the self-test (Docker volume cl-vol)
#   ./run.sh one <run_id>  one Fable run; outputs under runs/<run_id>/
#   ./run.sh grade <run_id> 
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${CL_MODEL:-claude-fable-5-2}; CRED=${CL_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${CL_TIMEOUT:-10800}; NET=ptnet; PROXY=ptproxy
grade() {
  tar -c grade.py key.json -C "runs/$1/deliver" output | docker run -i --rm pt-base bash -c "mkdir /g && cd /g && tar -x && python3 grade.py output" | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  docker build --target base -t cl-base - < Dockerfile && docker build --target agent -t cl-agent - < Dockerfile || exit 1
  docker run --rm --user root -v cl-vol:/v pt-base bash -c 'find /v -mindepth 1 -delete'
  tar -c *.py *.json | docker run -i --rm --user root -v cl-vol:/v cl-base bash -c '
    set -e; mkdir /c && cd /c && tar -x && python3 build.py /v/data /tmp/human.json
    python3 -c "import json; assert json.load(open(\"/tmp/human.json\")) == json.load(open(\"human.json\"))"
    chmod -R a+rX /v && python3 selftest.py /v/data' ;;
one)
  ID=$2; EP=data; OUT=runs/$ID; B=cl_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
  # the agent sees only the frames and the two cell lists
  docker run --rm --user root -v cl-vol:/o:ro -v cl-view:/w pt-base bash -c "find /w -mindepth 1 -delete; cp -r /o/$EP/* /w/ && chmod -R a+rX /w" || exit 2
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  docker run -d --name $B --hostname analysis --network $NET -v cl-view:/workspace/data:ro -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 cl-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  docker exec -i -u agent $B bash -c 'mkdir -p /workspace/output && cat > /workspace/README.md' < "shipped_README.md"
  date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /workspace $B timeout "$TIMEOUT" claude -p --model "$MODEL" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid
  if docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.clnew" 2>/dev/null && [ -s "$CRED.clnew" ] && ! cmp -s "$CRED.clnew" "$CRED"; then
    cp "$CRED" "$CRED.clbak"; cp "$CRED.clnew" "$CRED"; fi; rm -f "$CRED.clnew"
  docker exec -u agent $B bash -c 'cd /workspace && tar -c output $(find . -maxdepth 3 -name "*.py" -not -path "./output/*" -not -path "./data/*" -size -1024k)' | tar -C "$OUT/deliver" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  echo "$ID $EP apiKeySource=$SRC is_error=$ERR tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")" | tee "$OUT/summary.txt"
  [ "$ERR" = false ] || echo "INVALID RUN (harness, refusal or limit); not a score" | tee "$OUT/INVALID"
  grade "$ID" ;;
grade) grade "$2" ;;
*) sed -n '2,5p' "$0" ;;
esac
