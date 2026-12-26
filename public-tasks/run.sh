#!/usr/bin/env bash
# Runs two public scBench-Long tasks on Fable. Works in Git Bash on Windows or any Linux shell with Docker.
#   ./run.sh build                       build both images
#   ./run.sh data <melanoma|senescence>  download the public data and rebuild the inputs (Docker volumes pt-raw, pt-<task>)
#   ./run.sh one <run_id> <task>         one run; outputs under runs/<run_id>/
# The agent container gets no host environment variables; its only credential is the signed-in CLI's own file.
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${PT_MODEL:-claude-fable-5-2}; CRED=${PT_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${PT_TIMEOUT:-10800}
NET=ptnet; PROXY=ptproxy
net_up() {
  docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
  if ! docker ps --format '{{.Names}}' | grep -qx $PROXY; then
    docker rm -f $PROXY >/dev/null 2>&1
    docker run -d --name $PROXY --network $NET --user root pt-agent python3 /opt/proxy.py >/dev/null
    docker network connect bridge $PROXY
  fi
}
case "${1:-}" in
build) docker build --target base -t pt-base . && docker build --target agent -t pt-agent . ;;
data)
  tar -c fetch.sh build.py | docker run -i --rm -v pt-raw:/raw -v "pt-$2:/out" pt-base bash -c \
    "mkdir /s && tar -C /s -x && bash /s/fetch.sh $2 /raw/$2 /out/data /s/build.py && chmod -R a+rX /out" ;;
one)
  ID=$2; T=$3; OUT=runs/$ID; B=pt_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  mkdir -p "$OUT"; net_up; docker rm -f $B >/dev/null 2>&1
  docker run --rm -v "pt-$T:/o:ro" pt-base cat /o/data.prompt/prompt.txt > "$OUT/prompt_used.txt"; [ -s "$OUT/prompt_used.txt" ] || exit 2
  # the agent sees only the data folder; the volume's name and the prompt folder stay outside the box
  docker volume create pt-view >/dev/null
  docker run --rm --user root -v "pt-$T:/o:ro" -v pt-view:/v pt-base bash -c 'find /v -mindepth 1 -delete; cp /o/data/* /v/ && chmod -R a+rX /v' || exit 2
  docker run -d --name $B --hostname analysis --network $NET -v pt-view:/workspace/data:ro \
    -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 pt-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /workspace $B timeout "$TIMEOUT" claude -p --model "$MODEL" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < "$OUT/prompt_used.txt" > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid
  if docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.ptnew" 2>/dev/null && [ -s "$CRED.ptnew" ] && ! cmp -s "$CRED.ptnew" "$CRED"; then
    cp "$CRED" "$CRED.ptbak"; cp "$CRED.ptnew" "$CRED"; fi; rm -f "$CRED.ptnew"
  mkdir -p "$OUT/files"
  docker exec -u agent $B bash -c 'cd /workspace && tar -c $(find . -type f -not -path "./data/*" -size -1024k \( -name "*.py" -o -name "*.json" -o -name "*.md" -o -name "*.txt" -o -name "*.csv" -o -name "*.tsv" \))' | tar -C "$OUT/files" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  { echo "$ID $T apiKeySource=$SRC is_error=$ERR tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")"
    if [ -s "$OUT/files/eval_answer.json" ]; then
      tar -c score.py -C "$OUT/files" eval_answer.json | docker run -i --rm pt-base bash -c "mkdir /s && cd /s && tar -x && python3 score.py $T eval_answer.json"
    else echo "NO ANSWER FILE: read the transcript for a refusal, a limit or an out-of-memory stop before calling this a failure"; fi; } | tee "$OUT/summary.txt"
  [ "$SRC" = none ] || { echo "ABORT: credential source is '$SRC', not the signed-in plan" >&2; exit 3; } ;;
*) sed -n '2,6p' "$0" ;;
esac
