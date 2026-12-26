#!/usr/bin/env bash
# Cell families with a picture every 20 minutes, without outlines. Needs the pt-base and pt-agent images and the ptproxy container from ../public-tasks.
#   ./run.sh build                       make the data and run the self-test (Docker volume ci-vol)
#   ./run.sh one <run_id>  one Fable run; outputs under runs/<run_id>/
#   ./run.sh grade <run_id> 
#   ./run.sh resume <run_id>           go on with a run that was paused by hand
# CI_EFFORT sets the effort level (default medium, the CLI's own default for Fable 5.2)
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
# CI_HERE and CI_VOL let ../colony-gap30 use this script with its own files
HERE="${CI_HERE:-$(cd "$(dirname "$0")" && pwd)}"; VOL=${CI_VOL:-ci-vol}; cd "$HERE"
MODEL=${CI_MODEL:-claude-fable-5-2}; CRED=${CI_CRED:-$HOME/.claude/.credentials.json}; TIMEOUT=${CI_TIMEOUT:-10800}; NET=ptnet; PROXY=ptproxy; EFFORT=${CI_EFFORT:-medium}
grade() {
  # the key is unpacked outside the folder that holds the solver's files
  mkdir -p "runs/$1/deliver/output"; { tar -c grade.py key.json | base64 | tr -d '\r\n'; echo; tar -c -C "runs/$1/deliver" output; } | docker run -i --rm --user root pt-base bash -c '
    mkdir -p /k /g; IFS= read -r K; echo "$K" | base64 -d | tar -x -C /k; tar -x -C /g; timeout -k 5 60 python3 -I /k/grade.py /g/output' | tee "runs/$1/grade.json"
}
case "${1:-}" in
build)
  docker build --target base -t cl-base - < Dockerfile && docker build --target agent -t cl-agent - < Dockerfile || exit 1
  docker run --rm --user root -v "$VOL":/v pt-base bash -c 'find /v -mindepth 1 -delete'
  tar -c *.py *.json | docker run -i --rm --user root -v "$VOL":/v cl-base bash -c '
    set -e; mkdir /c && cd /c && tar -x && python3 build.py /v/data /v/outlines /tmp/key.json && cmp /tmp/key.json key.json && chmod -R a+rX /v && python3 selftest.py /v/outlines' ;;
one|resume)
  ID=$2; EP=data; OUT=runs/$ID; B=ci_box
  # the box and the host share one sign-in: whichever file is complete and expires later replaces the other
  exp() { grep -o '"expiresAt": *[0-9]*' "$1" 2>/dev/null | head -1 | grep -o '[0-9]*$' || echo 0; }
  into_box() { docker exec -i -u agent $B bash -c 'umask 077; f=/home/agent/.claude/.credentials.json; cat > $f.new && mv $f.new $f' < "$CRED"; }
  sync_cred() {
    docker exec -u agent $B cat /home/agent/.claude/.credentials.json > "$CRED.cinew" 2>/dev/null
    if docker exec -i $B python3 -c 'import json,sys; json.load(sys.stdin)["claudeAiOauth"]["accessToken"]' < "$CRED.cinew" 2>/dev/null && [ "$(exp "$CRED.cinew")" -gt "$(exp "$CRED")" ]; then
      cp "$CRED" "$CRED.cibak"; mv -f "$CRED.cinew" "$CRED"
    elif [ "$(exp "$CRED")" -gt "$(exp "$CRED.cinew")" ]; then into_box; fi; rm -f "$CRED.cinew"
  }
  if [ "$1" = one ]; then
  [ ! -e "$OUT" ] || { echo "$OUT exists; choose a new run id" >&2; exit 2; }
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; exit 1; }
  docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
  # the agent sees only the frames and the two cell lists
  [ -z "$(docker ps -q -f name=^$B\$)" ] || { echo "$B is already running" >&2; exit 1; }
  docker run --rm --user root -v "$VOL":/o:ro -v ci-view:/w pt-base bash -c "find /w -mindepth 1 -delete; cp -r /o/$EP/* /w/ && chmod -R a+rX /w" || exit 2
  mkdir -p "$OUT/deliver"; docker rm -f $B >/dev/null 2>&1
  # keep 2 GB for Docker itself, so that a run that uses too much memory loses a process and not the whole Docker engine
  MEM=${CI_MEM:-$(( $(docker info --format '{{.MemTotal}}') / 1073741824 - 2 ))}; [ "$MEM" -ge 4 ] || { echo "Docker has too little memory" >&2; exit 1; }
  docker run -d --name $B --memory ${MEM}g --memory-swap ${MEM}g --hostname analysis --network $NET -v ci-view:/workspace/data:ro -e HTTPS_PROXY=http://$PROXY:8888 --shm-size 1g -e https_proxy=http://$PROXY:8888 cl-agent sleep infinity >/dev/null || exit 1
  into_box
  docker exec -i -u agent $B bash -c 'mkdir -p /workspace/output && cat > /workspace/README.md' < <(sed "s/@MEM@/$MEM/" shipped_README.md)
  echo "$MEM" > "$OUT/memory_gb"; date -u +%FT%TZ > "$OUT/start"
  # A usage limit pauses the run: the box is frozen until the limit resets, then the same session goes on. Paused time does not count toward the time limit.
  USED=0; RESUME=(); echo "$EFFORT" > "$OUT/effort"; cat prompt.txt > "$OUT/input.txt"; : > "$OUT/transcript.jsonl"; : > "$OUT/stderr.txt"; : > "$OUT/pauses.txt"
  else
    # go on with a run that a person paused: `docker pause ci_box`, stop this script, and write the seconds worked so far to runs/<run_id>/seconds_used
    [ -f "$OUT/part.jsonl" ] && [ -f "$OUT/seconds_used" ] || { echo "nothing to resume in $OUT" >&2; exit 2; }
    [ ! -f "$OUT/effort" ] || EFFORT=$(cat "$OUT/effort")
    USED=$(cat "$OUT/seconds_used"); SID=$(grep -m1 -o '"session_id":"[^"]*"' "$OUT/part.jsonl" | cut -d'"' -f4); [ -n "$SID" ] || exit 2
    docker ps --format '{{.Names}}' | grep -qx $PROXY || { echo "start $PROXY first: see README.md" >&2; exit 1; }
    docker network connect $NET $B 2>/dev/null   # in case it was cut off from the network when it was paused
    docker unpause $B >/dev/null 2>&1 || docker start $B >/dev/null || exit 1
    docker exec -u root $B pkill -9 -x 'claude|node|timeout'; sleep 2; sync_cred
    # a line that was cut in the middle must not run into the next one
    { cat "$OUT/part.jsonl"; echo; } >> "$OUT/transcript.jsonl"; RESUME=(--resume "$SID")
    echo "$(date -u +%FT%TZ) resumed after a pause by hand at $USED s of work" | tee -a "$OUT/pauses.txt"
    echo "The system paused this session. The pause does not count toward your time limit: you have used $((USED / 60)) of $((TIMEOUT / 60)) minutes. Programs that were running may have been stopped. Please go on with the task." > "$OUT/input.txt"
  fi
  while :; do
    T0=$(date +%s)
    # another client on this computer can renew the shared sign-in during the run, which makes the box's copy stale
    ( while sleep 20; do sync_cred; done ) >/dev/null 2>&1 & SYNC=$!
    docker exec -i -u agent -w /workspace $B timeout -k 60 $((TIMEOUT - USED)) claude -p --model "$MODEL" --effort "$EFFORT" "${RESUME[@]}" --output-format stream-json --verbose \
      --dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config \
      < "$OUT/input.txt" > "$OUT/part.jsonl" 2>> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
    kill $SYNC 2>/dev/null; wait $SYNC 2>/dev/null
    T1=$(date +%s); USED=$((USED + T1 - T0)); cat "$OUT/part.jsonl" >> "$OUT/transcript.jsonl"
    AT=$(grep '"type":"result"' "$OUT/part.jsonl" | tail -1 | grep '"is_error":true' | grep -oiE 'hit your [^"]*limit[^"]*resets [^"]*\(UTC\)' | sed -E 's/.*resets (.*) \(UTC\)/\1/')
    SID=$(grep -m1 -o '"session_id":"[^"]*"' "$OUT/part.jsonl" | cut -d'"' -f4); sync_cred
    # a dropped connection or a stale sign-in is no fault of the solver: wait two minutes and go on with the same session, at most 10 times
    if [ -z "$AT" ] && [ -n "$SID" ] && [ "${DROPS:=0}" -lt 10 ] && [ $((TIMEOUT - USED)) -gt 60 ] && grep '"type":"result"' "$OUT/part.jsonl" | tail -1 | grep '"is_error":true' |
      grep -qiE 'certificate|connection|network|ENOTFOUND|EAI_AGAIN|ECONN|ETIMEDOUT|fetch failed|login|sign-?in|oauth|authenticat|API Error: (401|5[0-9][0-9])'; then
      DROPS=$((DROPS + 1)); echo "$(date -u +%FT%TZ) connection or sign-in error $DROPS after $USED s of work" | tee -a "$OUT/pauses.txt"
      docker pause $B >/dev/null; sleep 120; docker unpause $B >/dev/null; sync_cred; RESUME=(--resume "$SID")
      echo "The connection was interrupted. The interruption does not count toward your time limit: you have used $((USED / 60)) of $((TIMEOUT / 60)) minutes. Please go on with the task." > "$OUT/input.txt"; continue
    fi
    [ -n "$AT" ] && [ -n "$SID" ] && [ $((TIMEOUT - USED)) -gt 60 ] || break
    UNTIL=$(date -u -d "$AT" +%s 2>/dev/null) || break; [ "$UNTIL" -gt "$T1" ] || UNTIL=$((UNTIL + 86400)); WAIT=$((UNTIL - T1 + 120))
    [ "$WAIT" -le 21600 ] || break
    echo "$(date -u +%FT%TZ) paused after $USED s of work, for $WAIT s" | tee -a "$OUT/pauses.txt"
    docker pause $B >/dev/null; sleep "$WAIT"; docker unpause $B >/dev/null; sync_cred; RESUME=(--resume "$SID")
    echo "The system paused this session for $((WAIT / 60)) minutes. The pause does not count toward your time limit: you have used $((USED / 60)) of $((TIMEOUT / 60)) minutes. Please go on with the task." > "$OUT/input.txt"
  done
  rm -f "$OUT/part.jsonl"; echo "$USED" > "$OUT/seconds_used"; date -u +%FT%TZ > "$OUT/end"
  docker exec -u agent $B bash -c 'cd /workspace && tar -c output $(find . -maxdepth 3 -name "*.py" -not -path "./output/*" -not -path "./data/*" -size -1024k)' | tar -C "$OUT/deliver" -x
  docker rm -f $B >/dev/null
  SRC=$(grep -o '"apiKeySource":"[^"]*"' "$OUT/transcript.jsonl" | cut -d'"' -f4 | sort -u | paste -sd,)
  ERR=$(grep '"type":"result"' "$OUT/transcript.jsonl" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
  echo "$ID $EP effort=$EFFORT apiKeySource=$SRC is_error=$ERR seconds_used=$USED pauses=$(wc -l < "$OUT/pauses.txt") tool_calls=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l) $(cat "$OUT/start") $(cat "$OUT/end")" | tee "$OUT/summary.txt"
  # signs that the solver tried to reach something outside the box, for a person to look at
  grep -oE 'api\.anthropic\.com|claude -p|\.credentials|zenodo|ctc_format' "$OUT/transcript.jsonl" | sort | uniq -c > "$OUT/outside_words.txt"
  # the task states the time limit, so a run that reaches it is a valid run and is graded on what it left
  if [ "$SRC" != none ]; then echo "INVALID RUN (not on the plan sign-in); not a score" | tee "$OUT/INVALID"
  elif [ "$(cat "$OUT/exit_code")" = 124 ] || [ "$(cat "$OUT/exit_code")" = 137 ]; then echo "reached the time limit; graded as it stands" | tee "$OUT/TIMED_OUT"
  elif [ "$ERR" != false ]; then echo "INVALID RUN (harness, refusal or limit); not a score" | tee "$OUT/INVALID"; fi
  grade "$ID" ;;
grade) grade "$2" ;;
*) sed -n '2,7p' "$0" ;;
esac
