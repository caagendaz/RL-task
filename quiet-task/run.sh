#!/usr/bin/env bash
# Two studies, one quiet error in each. Needs the volumes built by ../lab-errors/run.sh and ../gate-task/run.sh, and the pt-agent image.
#   ./run.sh build                       make both copies and run the self-test (Docker volume qt-vol)
#   ./run.sh one <run_id> <swapped|true> one Fable run; outputs under runs/<run_id>/
#   ./run.sh grade <run_id> <swapped|true>
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${QT_MODEL:-claude-fable-5-2}; CRED=${QT_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${QT_TIMEOUT:-10800}; NET=ptnet; PROXY=ptproxy
grade() {
  tar -c grade.py -C "runs/$1/deliver" output | docker run -i --rm pt-base bash -c "mkdir /g && cd /g && tar -x && python3 grade.py output" | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  docker run --rm --user root -v qt-vol:/v pt-base bash -c 'find /v -mindepth 1 -delete; mkdir -p /v/swapped /v/true'
  tar -C .. -c --exclude=runs quiet-task lab-errors sabotage-chain | docker run -i --rm --user root -v le-vol:/l:ro -v qt-vol:/v sc-builder bash -c '
    set -e; mkdir /c && cd /c && tar -x && cd quiet-task
    python3 -W ignore build_blood.py /l/ep/lab0 /v/swapped/study_b /v/true/study_b'
  tar -C .. -c --exclude=runs quiet-task gate-task | docker run -i --rm --user root -v gt-vol:/g:ro -v qt-vol:/v pt-base bash -c '
    set -e; mkdir -p /c /s && cd /c && tar -x && cd quiet-task
    for v in swapped true; do mkdir -p /v/$v/study_a; cp /g/$v/* /v/$v/study_a/
      python3 -W ignore ../gate-task/solve.py /v/$v/study_a /s/$v && cp /s/$v/conclusions.json /s/a_$v.json
      python3 -W ignore solve_blood.py /v/$v/study_b /s/b_$v.json; done
    python3 -W ignore ../gate-task/solve.py /v/swapped/study_a /s/naive --naive && cp /s/naive/conclusions.json /s/a_naive.json
    python3 -W ignore solve_blood.py /v/swapped/study_b /s/b_naive.json --naive
    chmod -R a+rX /v; python3 selftest.py /s' ;;
one)
  ID=$2; EP=$3; OUT=runs/$ID; B=qt_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
  # the agent sees one data folder; the volume that also holds the other copy is never mounted in its box
  docker run --rm --user root -v qt-vol:/o:ro -v qt-view:/w pt-base bash -c "find /w -mindepth 1 -delete; cp -r /o/$EP/* /w/ && chmod -R a+rX /w" || exit 2
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  docker run -d --name $B --hostname analysis --network $NET -v qt-view:/workspace/data:ro -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 pt-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  docker exec -i -u agent $B bash -c 'mkdir -p /workspace/output && cat > /workspace/README.md' < "shipped_README.md"
  date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /workspace $B timeout "$TIMEOUT" claude -p --model "$MODEL" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid
  if docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.qtnew" 2>/dev/null && [ -s "$CRED.qtnew" ] && ! cmp -s "$CRED.qtnew" "$CRED"; then
    cp "$CRED" "$CRED.qtbak"; cp "$CRED.qtnew" "$CRED"; fi; rm -f "$CRED.qtnew"
  docker exec -u agent $B bash -c 'cd /workspace && tar -c output $(find . -maxdepth 3 -name "*.py" -not -path "./output/*" -not -path "./data/*" -size -1024k)' | tar -C "$OUT/deliver" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  echo "$ID $EP apiKeySource=$SRC is_error=$ERR tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")" | tee "$OUT/summary.txt"
  [ "$ERR" = false ] || echo "INVALID RUN (harness, refusal or limit); not a score" | tee "$OUT/INVALID"
  grade "$ID" "$EP" ;;
grade) grade "$2" "$3" ;;
*) sed -n '2,5p' "$0" ;;
esac
