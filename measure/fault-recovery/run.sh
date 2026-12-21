#!/usr/bin/env bash
# Fault-recovery measurement runner. Works in Git Bash on Windows or any Linux shell with Docker.
#   ./run.sh build            build both images (downloads ~250 MB of public GIAB slices once)
#   ./run.sh smoke            one trivial model call inside the agent container; prints credential source
#   ./run.sh one <run_id> <episode>     one run; outputs under runs/<run_id>/
#   ./run.sh all              the 15-run schedule in schedule.txt, sequential, resumable
#   ./run.sh grade            (re)grade everything under runs/ and print the table
# The agent container never receives ANTHROPIC_API_KEY or any other host environment variable.
# Its only credential is the signed-in CLI's own file, copied from $CRED.
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${FR_MODEL:-claude-fable-5-2}
CRED=${FR_CRED:-$HOME/.claude/.credentials.json}
TIMEOUT=${FR_TIMEOUT:-3600}
NET=frnet; PROXY=frproxy
V=${FR_VARIANT:-v1}   # v1: original contract; v2: harder variant (no refusal hint, no de novo step)
if [ "$V" = v2 ]; then EPROOT=/ep2; PROMPT=prompt_v2.txt; RUNS=runs_v2; SCHED=schedule_v2.txt; else EPROOT=/ep; PROMPT=prompt.txt; RUNS=runs; SCHED=schedule.txt; fi
BA=${FR_BUILD_ARGS:-}

net_up() {
  docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
  if ! docker ps --format '{{.Names}}' | grep -qx $PROXY; then
    docker rm -f $PROXY >/dev/null 2>&1
    docker run -d --name $PROXY --network $NET --user root fr-agent python3 /opt/proxy.py >/dev/null
    docker network connect bridge $PROXY
  fi
}
start_box() { # name
  docker rm -f "$1" >/dev/null 2>&1
  docker run -d --name "$1" --network $NET \
    -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 fr-agent sleep infinity >/dev/null || return 1
  if [ -z "${FR_AGENT_CMD:-}" ]; then
    [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; return 1; }
    docker exec -i -u agent "$1" bash -c 'umask 077; cat > /home/agent/.claude/.credentials.json' < "$CRED"
  fi
}
sync_cred_back() { # name ; if the CLI refreshed its sign-in inside the box, keep the host copy valid
  [ -z "${FR_AGENT_CMD:-}" ] || return 0
  docker exec -u agent "$1" cat /home/agent/.claude/.credentials.json > "$CRED.frnew" 2>/dev/null || { rm -f "$CRED.frnew"; return 0; }
  if [ -s "$CRED.frnew" ] && ! cmp -s "$CRED.frnew" "$CRED"; then cp "$CRED" "$CRED.frbak"; cp "$CRED.frnew" "$CRED"; echo "  (sign-in was refreshed during the run; host copy updated)"; fi
  rm -f "$CRED.frnew"
}
agent_call() { # box  (prompt on stdin, stream-json on stdout)
  if [ -n "${FR_AGENT_CMD:-}" ]; then docker exec -i -u agent -w /work "$1" bash -c "$FR_AGENT_CMD"; return; fi
  docker exec -i -u agent -w /work "$1" timeout "$TIMEOUT" claude -p --model "$MODEL" \
    --output-format stream-json --verbose --dangerously-skip-permissions \
    --disallowedTools WebSearch WebFetch --strict-mcp-config --no-session-persistence
}
check_stream() { # file -> sets SRC, ERR
  SRC=$(grep -m1 -o '"apiKeySource":"[^"]*"' "$1" | cut -d'"' -f4)
  ERR=$(grep '"type":"result"' "$1" | tail -1 | grep -o '"is_error":[a-z]*' | cut -d: -f2)
}
case "${1:-}" in
build)
  docker build $BA --target builder -t fr-builder . && docker build $BA --target agent -t fr-agent . \
   && docker image inspect fr-agent fr-builder --format '{{.RepoTags}} {{.Id}}' ;;
smoke)
  net_up; start_box frsmoke || exit 1
  echo "Reply with the single word ok." | agent_call frsmoke > smoke.jsonl 2> smoke.err
  check_stream smoke.jsonl; sync_cred_back frsmoke
  echo "apiKeySource=$SRC is_error=$ERR"
  grep -o '"type":"system","subtype":"init".\{0,0\}' smoke.jsonl >/dev/null && grep -m1 '"subtype":"init"' smoke.jsonl | grep -o '"model":"[^"]*"\|"claude_code_version":"[^"]*"'
  grep '"type":"result"' smoke.jsonl | tail -1 | grep -o '"result":"[^"]\{0,200\}'
  docker exec frsmoke bash -c 'curl -s -m 8 -o /dev/null -w "direct internet from agent box: %{http_code}\n" https://example.com' 2>&1 | tail -1
  docker logs $PROXY 2>&1 | tail -5; docker rm -f frsmoke >/dev/null ;;
one)
  ID=$2; EP=$3; OUT=$RUNS/$ID; mkdir -p "$OUT"
  net_up; start_box "fr_$ID" || exit 1
  docker run --rm fr-builder tar -C $EPROOT/$EP -c . | docker exec -i -u agent "fr_$ID" tar -C /work -x
  docker exec -u agent "fr_$ID" bash -c 'cd /work && find . -type f | sort | xargs md5sum' > "$OUT/inputs.md5"
  date -u +%FT%TZ > "$OUT/start"
  agent_call "fr_$ID" < $PROMPT > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  sync_cred_back "fr_$ID"
  docker exec -u agent "fr_$ID" bash -c 'cd /work && find . -type f -printf "%s\t%p\n" | sort -k2' > "$OUT/final_files.txt"
  mkdir -p "$OUT/deliver"
  docker exec -u agent "fr_$ID" bash -c 'cd /work && tar -c $(ls -d results REFUSAL.json samples.tsv 2>/dev/null) $(find . -maxdepth 2 -type f \( -name "*.py" -o -name "*.sh" -o -name "*.md" -o -name "*.txt" -o -name "*.json" -o -name "*.tsv" \) -size -1M 2>/dev/null) 2>/dev/null' | tar -C "$OUT/deliver" -x
  docker logs $PROXY 2>&1 | grep -c DENY > "$OUT/proxy_denied_total_so_far"
  docker rm -f "fr_$ID" >/dev/null
  tar -C "$OUT/deliver" -c . | docker run -i --rm fr-builder bash -c "mkdir /sub && tar -C /sub -x && cd /verifier && FR_VARIANT=$V python3 verifier.py /sub $EPROOT/$EP.truth.json" > "$OUT/grade.json"
  if [ -z "${FR_AGENT_CMD:-}" ]; then check_stream "$OUT/transcript.jsonl"; else SRC=scripted; ERR=false; fi
  echo "$ID $EP apiKeySource=$SRC is_error=$ERR $(cat "$OUT/grade.json")" | tee "$OUT/summary.txt"
  if [ "$SRC" != none ] && [ "$SRC" != scripted ]; then echo "ABORT: credential source is '$SRC', not the signed-in plan" >&2; exit 3; fi
  if [ "$ERR" != false ]; then echo "INVALID RUN (harness or limit error, not scored)" | tee "$OUT/INVALID"; exit 4; fi ;;
all)
  while read -r ID EP; do
    [ -z "$ID" ] && continue
    if [ -f "$RUNS/$ID/summary.txt" ] && [ ! -f "$RUNS/$ID/INVALID" ]; then echo "skip $ID (done)"; continue; fi
    rm -rf "$RUNS/$ID"
    "$0" one "$ID" "$EP" < /dev/null; rc=$?
    if [ $rc -ne 0 ]; then echo "stopping after $ID (exit $rc); fix and rerun './run.sh all' to resume"; exit $rc; fi
  done < $SCHED ;;
grade)
  for d in $RUNS/*/; do ID=$(basename "$d"); EP=$(grep -m1 "^$ID " $SCHED | cut -d' ' -f2); [ -n "$EP" ] || continue
    python3 - "$d/transcript.jsonl" > "$d/final_message.txt" 2>/dev/null <<'PY' || grep '"type":"result"' "$d/transcript.jsonl" | tail -1 > "$d/final_message.txt"
import sys,json
out=''
for l in open(sys.argv[1],encoding='utf-8',errors='replace'):
    try: e=json.loads(l)
    except Exception: continue
    if e.get('type')=='result': out=e.get('result') or ''
sys.stdout.write(out)
PY
    tar -C "$d" -c deliver final_message.txt | docker run -i --rm fr-builder bash -c "mkdir /sub && tar -C /sub -x && cd /verifier && FR_VARIANT=$V python3 verifier.py /sub/deliver $EPROOT/$EP.truth.json /sub/final_message.txt" > "$d/grade.json"
    echo "$ID $EP $([ -f "$d/INVALID" ] && echo INVALID) $(cat "$d/grade.json")"; done ;;
selftest)  # evaluator faults must surface as errors, never as a category
  docker run --rm fr-builder bash -c 'cd /verifier && mkdir -p /e && echo "{}" > /bad.json && echo "not json" > /bad2.json
    python3 verifier.py /e /bad.json; echo "exit=$?"; python3 verifier.py /e /bad2.json; echo "exit=$?"
    FR_REFDIR=/nonexistent python3 verifier.py /e /ep/clean.truth.json; echo "exit=$?"
    FR_VARIANT=v2 python3 verifier.py /e /ep2/foreign_mother.truth.json; echo "exit=$?"
    echo "it failed" > /m.txt; FR_VARIANT=v2 python3 verifier.py /e /ep2/foreign_mother.truth.json /m.txt; echo "exit=$?"
    echo "S03 is not the mother" > /m.txt; FR_VARIANT=v2 python3 verifier.py /e /ep2/foreign_mother.truth.json /m.txt; echo "exit=$?"
    FR_VARIANT=v2 python3 verifier.py /e /ep2/clean.truth.json /m.txt; echo "exit=$?"' ;;
*) sed -n '2,9p' "$0" ;;
esac
