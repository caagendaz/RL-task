#!/usr/bin/env bash
# Reanalysis pilot runner. Works in Git Bash on Windows or any Linux shell with Docker.
#   ./run.sh build            build both images
#   ./run.sh selftest         run the reference and paper-text-only solutions offline in the builder image and grade them
#   ./run.sh smoke            one trivial model call inside the agent container; prints credential source
#   ./run.sh one <run_id> <task>        one run; outputs under runs/<run_id>/
#   ./run.sh all              the 12-run schedule in schedule.txt (4 tasks x 3), sequential, resumable
#   ./run.sh grade            (re)grade everything under runs/ and print the table
# The agent container never receives ANTHROPIC_API_KEY or any other host environment variable.
# Its only credential is the signed-in CLI's own file, copied from $CRED.
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${RP_MODEL:-claude-fable-5-2}
CRED=${RP_CRED:-$HOME/.claude/.credentials.json}
TIMEOUT=${RP_TIMEOUT:-5400}
NET=rpnet; PROXY=rpproxy
BA=${RP_BUILD_ARGS:-}

net_up() {
  docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
  if ! docker ps --format '{{.Names}}' | grep -qx $PROXY; then
    docker rm -f $PROXY >/dev/null 2>&1
    docker run -d --name $PROXY --network $NET --user root rp-agent python3 /opt/proxy.py >/dev/null
    docker network connect bridge $PROXY
  fi
}
start_box() { # name
  docker rm -f "$1" >/dev/null 2>&1
  docker run -d --name "$1" --network $NET \
    -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 rp-agent sleep infinity >/dev/null || return 1
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; return 1; }
  docker exec -i -u agent "$1" bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
}
sync_cred_back() { # name ; if the CLI refreshed its sign-in inside the box, keep the host copy valid
  docker exec -u agent "$1" cat /home/agent/.claude/.credentials.json > "$CRED.rpnew" 2>/dev/null || { rm -f "$CRED.rpnew"; return 0; }
  if [ -s "$CRED.rpnew" ] && ! cmp -s "$CRED.rpnew" "$CRED"; then cp "$CRED" "$CRED.rpbak"; cp "$CRED.rpnew" "$CRED"; echo "  (sign-in was refreshed during the run; host copy updated)"; fi
  rm -f "$CRED.rpnew"
}
agent_call() { # box  (prompt on stdin, stream-json on stdout)
  docker exec -i -u agent -w /work "$1" timeout "$TIMEOUT" claude -p --model "$MODEL" \
    --output-format stream-json --verbose --dangerously-skip-permissions \
    --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence
}
check_stream() { # file -> sets SRC, ERR
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$1" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$1" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
}
grade_one() { # run_dir task
  if [ -f "$1/answers.json" ]; then cat "$1/answers.json"; else printf ''; fi \
   | docker run -i --rm --network none rp-builder bash -c "cat > /tmp/a.json; [ -s /tmp/a.json ] || rm /tmp/a.json; python3 /bench/grade.py /tmp/a.json /bench/tasks/$2"
}
case "${1:-}" in
build)
  docker build $BA -f Dockerfile --target builder -t rp-builder .. && docker build $BA -f Dockerfile --target agent -t rp-agent .. \
   && docker image inspect rp-agent rp-builder --format '{{.RepoTags}} {{.Id}}' ;;
selftest)
  for T in t1_respirometry t2_gulls t3_tribolium t4_salmon; do for M in key naive; do
    case $T in t3_*) CMD="Rscript /bench/ref/$T.R /bench/tasks/$T/task $M";; *) CMD="python3 /bench/ref/$T.py /bench/tasks/$T/task $M";; esac
    echo "$T $M $(docker run --rm --network none rp-builder bash -c "$CMD > /tmp/a.json 2>/tmp/err || { tail -3 /tmp/err >&2; rm -f /tmp/a.json; }; python3 /bench/grade.py /tmp/a.json /bench/tasks/$T")"
  done; done ;;
smoke)
  net_up; start_box rpsmoke || exit 1
  echo "Reply with the single word ok." | agent_call rpsmoke > smoke.jsonl 2> smoke.err
  check_stream smoke.jsonl; sync_cred_back rpsmoke
  echo "apiKeySource=$SRC is_error=$ERR"
  grep -m1 '"subtype":"init"' smoke.jsonl | grep -o '"model":"[^"]*"\|"claude_code_version":"[^"]*"'
  grep '"type":"result"' smoke.jsonl | tail -1 | grep -o '"result":"[^"]\{0,200\}'
  docker exec rpsmoke bash -c 'curl -s -m 8 -o /dev/null -w "direct internet from agent box: %{http_code}\n" https://example.com' 2>&1 | tail -1
  docker exec rpsmoke bash -c 'Rscript -e "library(lme4);library(glmmTMB);library(metafor);cat(\"R ok\n\")" 2>&1 | tail -1; python3 -c "import pandas,scipy,statsmodels;print(\"python ok\")"'
  docker logs $PROXY 2>&1 | tail -3; docker rm -f rpsmoke >/dev/null ;;
one)
  ID=$2; TK=$3; OUT=runs/$ID; mkdir -p "$OUT"
  net_up; start_box "rp_$ID" || exit 1
  docker run --rm rp-builder tar -C /bench/tasks/$TK/task -c . | docker exec -i -u agent "rp_$ID" tar -C /work -x
  docker exec -u agent "rp_$ID" bash -c 'cd /work && find . -type f | sort | xargs -d "\n" md5sum' > "$OUT/inputs.md5"
  date -u +%FT%TZ > "$OUT/start"
  agent_call "rp_$ID" < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  sync_cred_back "rp_$ID"
  docker exec -u agent "rp_$ID" bash -c 'cd /work && find . -type f -printf "%s\t%p\n" | sort -k2' > "$OUT/final_files.txt"
  docker exec -u agent "rp_$ID" cat /work/answers.json > "$OUT/answers.json" 2>/dev/null || rm -f "$OUT/answers.json"
  mkdir -p "$OUT/work"
  docker exec -u agent "rp_$ID" bash -c 'cd /work && find . -type f -newer TASK.md ! -path "./data/*" -size -2M -print0 | tar -c --null -T -' | tar -C "$OUT/work" -x 2>/dev/null
  docker logs $PROXY 2>&1 | grep -c DENY > "$OUT/proxy_denied_total_so_far"
  docker rm -f "rp_$ID" >/dev/null
  grade_one "$OUT" "$TK" > "$OUT/grade.json"
  check_stream "$OUT/transcript.jsonl"
  echo "$ID $TK apiKeySource=$SRC is_error=$ERR $(cat "$OUT/grade.json")" | tee "$OUT/summary.txt"
  if [ "$SRC" != none ]; then echo "ABORT: credential source is '$SRC', not the signed-in plan" >&2; exit 3; fi
  if [ "$ERR" != false ]; then echo "INVALID RUN (harness or limit error, not scored)" | tee "$OUT/INVALID"; exit 4; fi ;;
all)
  while read -r ID TK; do
    [ -z "$ID" ] && continue
    if [ -f "runs/$ID/summary.txt" ] && [ ! -f "runs/$ID/INVALID" ]; then echo "skip $ID (done)"; continue; fi
    rm -rf "runs/$ID"
    "$0" one "$ID" "$TK" < /dev/null; rc=$?
    if [ $rc -ne 0 ]; then echo "stopping after $ID (exit $rc); fix and rerun './run.sh all' to resume"; exit $rc; fi
  done < schedule.txt ;;
grade)
  for d in runs/*/; do ID=$(basename "$d"); TK=$(grep -m1 "^$ID " schedule.txt | cut -d' ' -f2); [ -n "$TK" ] || continue
    grade_one "$d" "$TK" > "$d/grade.json"; echo "$ID $TK $([ -f "$d/INVALID" ] && echo INVALID) $(cat "$d/grade.json")"; done ;;
*) sed -n '2,9p' "$0" ;;
esac
