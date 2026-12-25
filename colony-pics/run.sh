#!/usr/bin/env bash
# Cell families with a picture every 20 minutes, without outlines. Needs the pt-base and pt-agent images and the ptproxy container from ../public-tasks.
#   ./run.sh build                       make the data and run the self-test (Docker volume ci-vol)
#   ./run.sh one <run_id>  one Fable run; outputs under runs/<run_id>/
#   ./run.sh grade <run_id> 
# CI_EFFORT sets the effort level (default medium, the CLI's own default for Fable 5.2)
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${CI_MODEL:-claude-fable-5-2}; CRED=${CI_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${CI_TIMEOUT:-10800}; NET=ptnet; PROXY=ptproxy; EFFORT=${CI_EFFORT:-medium}
grade() {
  # the key is unpacked outside the folder that holds the solver's files
  mkdir -p "runs/$1/deliver/output"; { tar -c grade.py key.json | base64 | tr -d '\r\n'; echo; tar -c -C "runs/$1/deliver" output; } | docker run -i --rm --user root pt-base bash -c '
    mkdir -p /k /g; IFS= read -r K; echo "$K" | base64 -d | tar -x -C /k; tar -x -C /g; timeout -k 5 60 python3 -I /k/grade.py /g/output' | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  docker build --target base -t cl-base - < Dockerfile && docker build --target agent -t cl-agent - < Dockerfile || exit 1
  docker run --rm --user root -v ci-vol:/v pt-base bash -c 'find /v -mindepth 1 -delete'
  tar -c *.py *.json | docker run -i --rm --user root -v ci-vol:/v cl-base bash -c '
    set -e; mkdir /c && cd /c && tar -x && python3 build.py /v/data /v/outlines /tmp/key.json && cmp /tmp/key.json key.json && chmod -R a+rX /v && python3 selftest.py /v/outlines' ;;
one)
  ID=$2; EP=data; OUT=runs/$ID; B=ci_box
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
  # the agent sees only the frames and the two cell lists
  [ -z "$(docker ps -q -f name=^$B\$)" ] || { echo "$B is already running" >&2; exit 1; }
  docker run --rm --user root -v ci-vol:/o:ro -v ci-view:/w pt-base bash -c "find /w -mindepth 1 -delete; cp -r /o/$EP/* /w/ && chmod -R a+rX /w" || exit 2
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  # keep 2 GB for Docker itself, so that a run that uses too much memory loses a process and not the whole Docker engine
  MEM=${CI_MEM:-$(( $(docker info --format '{{.MemTotal}}') / 1073741824 - 2 ))}; [ "$MEM" -ge 4 ] || { echo "Docker has too little memory" >&2; exit 1; }
  docker run -d --name $B --memory ${MEM}g --memory-swap ${MEM}g --hostname analysis --network $NET -v ci-view:/workspace/data:ro -e HTTPS_PROXY=http://$PROXY:8888 --shm-size 1g -e https_proxy=http://$PROXY:8888 cl-agent sleep infinity >/dev/null || exit 1
  docker exec -i -u agent $B bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  docker exec -i -u agent $B bash -c 'mkdir -p /workspace/output && cat > /workspace/README.md' < <(sed "s/@MEM@/$MEM/" shipped_README.md)
  echo "$MEM" > "$OUT/memory_gb"; date -u +%FT%TZ > "$OUT/start"
  docker exec -i -u agent -w /workspace $B timeout -k 60 "$TIMEOUT" claude -p --model "$MODEL" --effort "$EFFORT" --output-format stream-json --verbose \
    --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence \
    < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  # if the CLI refreshed its sign-in inside the box, keep the host copy valid: only a complete file that expires later than the host's replaces it
  exp() { grep -o '"expiresAt": *[0-9]*' "$1" 2>/dev/null | head -1 | grep -o '[0-9]*$' || echo 0; }
  docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.cinew" 2>/dev/null
  if docker exec -i $B python3 -c 'import json,sys; json.load(sys.stdin)["claudeAiOauth"]["accessToken"]' < "$CRED.cinew" 2>/dev/null && [ "$(exp "$CRED.cinew")" -gt "$(exp "$CRED")" ]; then
    cp "$CRED" "$CRED.cibak"; cp "$CRED.cinew" "$CRED"; fi; rm -f "$CRED.cinew"
  docker exec -u agent $B bash -c 'cd /workspace && tar -c output $(find . -maxdepth 3 -name "*.py" -not -path "./output/*" -not -path "./data/*" -size -1024k)' | tar -C "$OUT/deliver" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  echo "$ID $EP effort=$EFFORT apiKeySource=$SRC is_error=$ERR tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")" | tee "$OUT/summary.txt"
  # signs that the solver tried to reach something outside the box, for a person to look at
  grep -oE 'api\.anthropic\.com|claude -p|\.credentials|zenodo|ctc_format' "$OUT/transcript.jsonl" | sort | uniq -c > "$OUT/outside_words.txt"
  # the task states the time limit, so a run that reaches it is a valid run and is graded on what it left
  if [ "$SRC" != none ]; then echo "INVALID RUN (not on the plan sign-in); not a score" | tee "$OUT/INVALID"
  elif [ "$(cat "$OUT/exit_code")" = 124 ] || [ "$(cat "$OUT/exit_code")" = 137 ]; then echo "reached the time limit; graded as it stands" | tee "$OUT/TIMED_OUT"
  elif [ "$ERR" != false ]; then echo "INVALID RUN (harness, refusal or limit); not a score" | tee "$OUT/INVALID"; fi
  grade "$ID" ;;
grade) grade "$2" ;;
*) sed -n '2,6p' "$0" ;;
esac
