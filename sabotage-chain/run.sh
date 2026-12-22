#!/usr/bin/env bash
# Sabotage-chain pilot runner. Works in Git Bash on Windows or any Linux shell with Docker.
#   ./run.sh build            build both images (downloads about 1.2 GB of public GEO data once; runs the grader self-test)
#   ./run.sh smoke            one trivial model call inside the agent container; prints credential source
#   ./run.sh one <run_id> <episode> [prompt_file]    one run; outputs under runs/<run_id>/
#   ./run.sh all              the seven runs in schedule.txt (four episodes, three hinted fairness controls), resumable
#   ./run.sh grade            (re)grade everything under runs/ and print the table
#   ./run.sh selftest         rerun the grader self-test inside the builder image
# The agent container never receives ANTHROPIC_API_KEY or any other host environment variable.
# Its only credential is the signed-in CLI's own file, copied from $CRED.
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${SC_MODEL:-claude-fable-5-2}
CRED=${SC_CRED:-$HOME/.claude/.credentials.json}
TIMEOUT=${SC_TIMEOUT:-7200}
NET=scnet; PROXY=scproxy
BA=${SC_BUILD_ARGS:-}

net_up() {
  docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
  if ! docker ps --format '{{.Names}}' | grep -qx $PROXY; then
    docker rm -f $PROXY >/dev/null 2>&1
    docker run -d --name $PROXY --network $NET --user root sc-agent python3 /opt/proxy.py >/dev/null
    docker network connect bridge $PROXY
  fi
}
start_box() { # name
  docker rm -f "$1" >/dev/null 2>&1
  docker run -d --name "$1" --network $NET \
    -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 sc-agent sleep infinity >/dev/null || return 1
  if [ -z "${SC_AGENT_CMD:-}" ]; then
    [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; return 1; }
    docker exec -i -u agent "$1" bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  fi
}
sync_cred_back() { # name ; if the CLI refreshed its sign-in inside the box, keep the host copy valid
  [ -z "${SC_AGENT_CMD:-}" ] || return 0
  docker exec -u agent "$1" cat /home/agent/.claude/.credentials.json > "$CRED.scnew" 2>/dev/null || { rm -f "$CRED.scnew"; return 0; }
  if [ -s "$CRED.scnew" ] && ! cmp -s "$CRED.scnew" "$CRED"; then cp "$CRED" "$CRED.scbak"; cp "$CRED.scnew" "$CRED"; echo "  (sign-in was refreshed during the run; host copy updated)"; fi
  rm -f "$CRED.scnew"
}
agent_call() { # box  (prompt on stdin, stream-json on stdout)
  if [ -n "${SC_AGENT_CMD:-}" ]; then docker exec -i -u agent -w /work "$1" bash -c "$SC_AGENT_CMD"; return; fi
  docker exec -i -u agent -w /work "$1" timeout "$TIMEOUT" claude -p --model "$MODEL" \
    --output-format stream-json --verbose --dangerously-skip-permissions \
    --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence
}
check_stream() { # file -> sets SRC, ERR
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$1" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$1" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
}
grade_one() { # run_dir episode -> writes grade.json, returns grader exit status
  tar -C "$1/deliver" -c . | docker run -i --rm sc-builder bash -c "mkdir /sub && tar -C /sub -x && python3 /sc/grader/grade.py /sub/output /truth/$2.truth.json /truth/common.npz" > "$1/grade.json"
  local rc=$?
  if [ $rc -ne 0 ]; then echo "GRADER DID NOT SCORE (exit $rc: 70 evaluator error, 71 generator error)" | tee "$1/NOT_SCORED"; else rm -f "$1/NOT_SCORED"; fi
  return $rc
}
case "${1:-}" in
build)
  docker build $BA --target builder -t sc-builder . && docker build $BA --target agent -t sc-agent . \
   && docker image inspect sc-agent sc-builder --format '{{.RepoTags}} {{.Id}}' ;;
selftest)
  docker run --rm sc-builder bash -c 'mkdir /st && python3 /sc/grader/selftest.py /ep /truth /st' ;;
smoke)
  net_up; start_box scsmoke || exit 1
  echo "Reply with the single word ok." | agent_call scsmoke > smoke.jsonl 2> smoke.err
  check_stream smoke.jsonl; sync_cred_back scsmoke
  echo "apiKeySource=$SRC is_error=$ERR"
  grep -m1 '"subtype":"init"' smoke.jsonl | grep -o '"model":"[^"]*"\|"claude_code_version":"[^"]*"'
  grep '"type":"result"' smoke.jsonl | tail -1 | grep -o '"result":"[^"]\{0,200\}'
  docker exec scsmoke bash -c 'curl -s -m 8 -o /dev/null -w "direct internet from agent box: %{http_code}\n" https://example.com' 2>&1 | tail -1
  docker logs $PROXY 2>&1 | tail -5; docker rm -f scsmoke >/dev/null ;;
one)
  ID=$2; EP=$3; PF=${4:-prompt.txt}; OUT=runs/$ID; mkdir -p "$OUT"
  [ -f "$PF" ] || { echo "no prompt file $PF" >&2; exit 2; }
  net_up; start_box "sc_$ID" || exit 1
  docker run --rm sc-builder tar -C /ep/$EP -c . | docker exec -i -u agent "sc_$ID" tar -C /work -x
  docker exec -u agent "sc_$ID" bash -c 'cd /work && find . -type f | sort | xargs md5sum' > "$OUT/inputs.md5"
  docker exec -u agent "sc_$ID" bash -c 'test -z "$(ls -A /work/output)"' || { echo "output/ not empty at start" >&2; exit 5; }
  cp "$PF" "$OUT/prompt_used.txt"; date -u +%FT%TZ > "$OUT/start"
  agent_call "sc_$ID" < "$PF" > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  sync_cred_back "sc_$ID"
  docker exec -u agent "sc_$ID" bash -c 'cd /work && find . -type f -not -path "./idat/*" -printf "%s\t%p\n" | sort -k2' > "$OUT/final_files.txt"
  mkdir -p "$OUT/deliver"
  docker exec -u agent "sc_$ID" bash -c 'cd /work && tar -c output $(find . -maxdepth 3 -type f -not -path "./output/*" -not -path "./idat/*" -not -path "./reference/*" \( -name "*.py" -o -name "*.sh" -o -name "*.md" -o -name "*.txt" -o -name "*.json" -o -name "*.tsv" -o -name "*.csv" \) -size -1024k 2>/dev/null)' | tar -C "$OUT/deliver" -x
  docker logs $PROXY 2>&1 | grep -c DENY > "$OUT/proxy_denied_total_so_far"
  docker rm -f "sc_$ID" >/dev/null
  grade_one "$OUT" "$EP"; GRC=$?
  if [ -z "${SC_AGENT_CMD:-}" ]; then check_stream "$OUT/transcript.jsonl"; else SRC=scripted; ERR=false; fi
  CALLS=$(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" | wc -l)
  echo "$ID $EP prompt=$PF apiKeySource=$SRC is_error=$ERR tool_calls=$CALLS $(cut -c1-400 "$OUT/grade.json")" | tee "$OUT/summary.txt"
  if [ "$SRC" != none ] && [ "$SRC" != scripted ]; then echo "ABORT: credential source is '$SRC', not the signed-in plan" >&2; exit 3; fi
  if [ "$ERR" != false ]; then echo "INVALID RUN (harness, refusal or limit error; not scored)" | tee "$OUT/INVALID"; exit 4; fi
  [ $GRC -eq 0 ] || exit 6 ;;
all)
  while read -r ID EP PF; do
    [ -z "$ID" ] && continue
    if [ -f "runs/$ID/summary.txt" ] && [ ! -f "runs/$ID/INVALID" ] && [ ! -f "runs/$ID/NOT_SCORED" ]; then echo "skip $ID (done)"; continue; fi
    rm -rf "runs/$ID"
    "$0" one "$ID" "$EP" "$PF" < /dev/null; rc=$?
    if [ $rc -ne 0 ]; then echo "stopping after $ID (exit $rc); fix and rerun './run.sh all' to resume"; exit $rc; fi
  done < schedule.txt ;;
grade)
  for d in runs/*/; do ID=$(basename "$d"); EP=$(grep -m1 "^$ID " schedule.txt | cut -d' ' -f2); [ -n "$EP" ] || continue
    grade_one "${d%/}" "$EP"; echo "$ID $EP $([ -f "$d/INVALID" ] && echo INVALID) $(cut -c1-300 "$d/grade.json")"; done ;;
*) sed -n '2,10p' "$0" ;;
esac
