#!/usr/bin/env bash
# One tumour family tree with a known answer. Needs the pt-base and pt-agent images and the ptproxy container from ../public-tasks.
#   ./run.sh build                       make the data and run the self-test (Docker volume tt-vol)
#   ./run.sh one <run_id>  one Fable run; outputs under runs/<run_id>/
#   ./run.sh grade <run_id> 
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${TT_MODEL:-claude-fable-5-2}; CRED=${TT_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${TT_TIMEOUT:-10800}; NET=ptnet; PROXY=ptproxy
grade() {
  tar -c grade.py -C "runs/$1/deliver" output | docker run -i --rm pt-base bash -c "mkdir /g && cd /g && tar -x && python3 grade.py output" | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  docker run --rm --user root -v tt-vol:/v pt-base bash -c 'find /v -mindepth 1 -delete'
  tar -c *.py | docker run -i --rm --user root -e OPENBLAS_NUM_THREADS=1 -v tt-vol:/v pt-base bash -c '
    set -e; mkdir /c && cd /c && tar -x && python3 simulate.py 11 /v/data /tmp/truth.json && chmod -R a+rX /v && python3 selftest.py /v/data 21 22 23 24 25' ;;
one)
  ID=$2; EP=data; OUT=runs/$ID; B=tt_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
  # the agent sees only the two data files
  docker run --rm --user root -v tt-vol:/o:ro -v tt-view:/w pt-base bash -c "find /w -mindepth 1 -delete; cp -r /o/$EP/* /w/ && chmod -R a+rX /w" || exit 2
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  docker run -d --name $B --hostname analysis --network $NET -v tt-view:/workspace/data:ro -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 pt-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  docker exec -i -u agent $B bash -c 'mkdir -p /workspace/output && cat > /workspace/README.md' < "shipped_README.md"
  date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /workspace $B timeout "$TIMEOUT" claude -p --model "$MODEL" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid
  if docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.ttnew" 2>/dev/null && [ -s "$CRED.ttnew" ] && ! cmp -s "$CRED.ttnew" "$CRED"; then
    cp "$CRED" "$CRED.ttbak"; cp "$CRED.ttnew" "$CRED"; fi; rm -f "$CRED.ttnew"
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
