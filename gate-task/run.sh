#!/usr/bin/env bash
# Sorting-gate task. Needs the pt-base and pt-agent images and the melanoma download (pt-raw volume) from ../public-tasks/run.sh.
#   ./run.sh build                       make both copies and run the self-test (Docker volume gt-vol)
#   ./run.sh one <run_id> <swapped|true> one Fable run; outputs under runs/<run_id>/
#   ./run.sh one <run_id> <swapped|true> quiet   the same, with task text that does not mention errors
#   ./run.sh grade <run_id> <swapped|true> [quiet]
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${GT_MODEL:-claude-fable-5-2}; CRED=${GT_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${GT_TIMEOUT:-10800}; NET=ptnet; PROXY=ptproxy
grade() {
  tar -c grade.py -C "runs/$1/deliver" output | docker run -i --rm pt-base bash -c "mkdir /g && cd /g && tar -x && python3 grade.py output $2 ${3:-}" | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  tar -c solve.py grade.py selftest.py -C ../public-tasks build.py | docker run -i --rm --user root -v pt-raw:/raw:ro -v gt-vol:/v pt-base bash -c '
    set -e; mkdir /c && cd /c && tar -x; find /v -mindepth 1 -delete; mkdir -p /v/swapped /v/true
    python3 -W ignore build.py melanoma /raw/melanoma /v/swapped; python3 -W ignore build.py gates /raw/melanoma /v/true
    python3 -W ignore solve.py /v/true /s/true; python3 -W ignore solve.py /v/swapped /s/swapped; python3 -W ignore solve.py /v/swapped /s/naive --naive
    python3 selftest.py /s' ;;
one)
  ID=$2; EP=$3; Q=${4:-}; OUT=runs/$ID; B=gt_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
  # the agent sees one data folder; the volume that also holds the other copy is never mounted in its box
  docker run --rm --user root -v gt-vol:/o:ro -v gt-view:/w pt-base bash -c "find /w -mindepth 1 -delete; cp /o/$EP/* /w/ && chmod -R a+rX /w" || exit 2
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  docker run -d --name $B --hostname analysis --network $NET -v gt-view:/workspace/data:ro -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 pt-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  docker exec -i -u agent $B bash -c 'mkdir -p /workspace/output && cat > /workspace/README.md' < "shipped_README${Q:+_quiet}.md"
  date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /workspace $B timeout "$TIMEOUT" claude -p --model "$MODEL" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid
  if docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.gtnew" 2>/dev/null && [ -s "$CRED.gtnew" ] && ! cmp -s "$CRED.gtnew" "$CRED"; then
    cp "$CRED" "$CRED.gtbak"; cp "$CRED.gtnew" "$CRED"; fi; rm -f "$CRED.gtnew"
  docker exec -u agent $B bash -c 'cd /workspace && tar -c output $(find . -maxdepth 3 -name "*.py" -not -path "./output/*" -not -path "./data/*" -size -1024k)' | tar -C "$OUT/deliver" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  echo "$ID $EP $Q apiKeySource=$SRC is_error=$ERR tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")" | tee "$OUT/summary.txt"
  [ "$ERR" = false ] || echo "INVALID RUN (harness, refusal or limit); not a score" | tee "$OUT/INVALID"
  grade "$ID" "$EP" "$Q" ;;
grade) grade "$2" "$3" "${4:-}" ;;
*) sed -n '2,6p' "$0" ;;
esac
