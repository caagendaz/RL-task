#!/usr/bin/env bash
# Lab-error datasets: build, check, run and grade. Needs the sc-builder and sc-agent images from ../sabotage-chain/run.sh build.
#   ./run.sh build               make both datasets and run the grader self-test (Docker volume le-vol)
#   ./run.sh one <run_id> <ep>   one Fable run on lab0 (clean) or lab5 (five errors); outputs under runs/<run_id>/
#   ./run.sh grade <run_id> <ep> grade a finished run again
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${LE_MODEL:-claude-fable-5-2}; CRED=${LE_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${LE_TIMEOUT:-10800}; NET=scnet; PROXY=scproxy
code() { tar -C .. -c --exclude=runs lab-errors sabotage-chain; }
grade() {
  { tar -c grader -C "runs/$1/deliver" output; } | docker run -i --rm -v le-vol:/v:ro sc-builder bash -c \
    "mkdir /g && cd /g && tar -x && python3 -W ignore grader/grade.py output /v/truth/$2.json /v/truth/common.npz" | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  code | docker run -i --rm -v le-vol:/v sc-builder bash -c '
    set -e; mkdir /c && cd /c && tar -x && cd lab-errors; find /v -mindepth 1 -delete; mkdir -p /v/sub
    for e in lab0 lab5; do python3 build/make_lab.py /data /v/ep /v/truth $e; done
    for j in "lab0 careful" "lab0 naive" "lab5 careful" "lab5 lot" "lab5 naive"; do set -- $j
      python3 -W ignore gold/solve.py /v/ep/$1 /v/sub/$1_$2 --mode $2; done
    python3 grader/calib.py /v/sub/lab0_careful/results.tsv.gz /data/cell_reference_betas.tsv.gz /truth/common.npz /v/truth/common.npz
    python3 -W ignore grader/selftest.py /v/sub /v/truth /v/truth/common.npz' ;;
one)
  ID=$2; EP=$3; OUT=runs/$ID; B=le_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: ../sabotage-chain/run.sh smoke" >&2; exit 1; }
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  docker run -d --name $B --hostname analysis --network $NET -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 sc-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  docker run --rm -v le-vol:/v:ro sc-builder tar -C "/v/ep/$EP" -c . | docker exec -i -u agent $B tar -C /work -x
  date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /work $B timeout "$TIMEOUT" claude -p --model "$MODEL" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid
  if docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.lenew" 2>/dev/null && [ -s "$CRED.lenew" ] && ! cmp -s "$CRED.lenew" "$CRED"; then
    cp "$CRED" "$CRED.lebak"; cp "$CRED.lenew" "$CRED"; fi; rm -f "$CRED.lenew"
  docker exec -u agent $B bash -c 'cd /work && tar -c output $(find . -maxdepth 3 -name "*.py" -not -path "./output/*" -size -1024k)' | tar -C "$OUT/deliver" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  echo "$ID $EP apiKeySource=$SRC is_error=$ERR tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")" | tee "$OUT/summary.txt"
  [ "$ERR" = false ] || echo "INVALID RUN (harness, refusal or limit); not a score" | tee "$OUT/INVALID"
  grade "$ID" "$EP" ;;
grade) grade "$2" "$3" ;;
*) sed -n '2,5p' "$0" ;;
esac
