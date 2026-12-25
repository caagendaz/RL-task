#!/usr/bin/env bash
# Large-scale reanalysis task runner. Works in Git Bash on Windows or any Linux shell with Docker.
#   ./run.sh build            build both images
#   ./run.sh fetch            download the 28.5 GB of raw reads and the reference into the Docker volume rl_reads (resumable)
#   ./run.sh selftest         grade the stored reference answers and the stored wrong-method answers offline
#   ./run.sh reference        run the reference solution inside the agent container (same limits, no model, no network) and grade it
#   ./run.sh smoke            one trivial model call inside the agent container; prints credential source, tools and resources
#   ./run.sh start <run_id>   start one run in the background; follow it with ./run.sh status <run_id>
#   ./run.sh status <run_id>  one line on where the run is
#   ./run.sh one <run_id>     one run in the foreground (what `start` runs)
#   ./run.sh grade <run_id>   (re)grade a finished run
# The agent container never receives ANTHROPIC_API_KEY or any other host environment variable.
# Its only credential is the signed-in CLI's own file, copied from $CRED.
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
MODEL=${RL_MODEL:-claude-fable-5-2}
CRED=${RL_CRED:-$HOME/.claude/.credentials.json}
HOURS=${RL_HOURS:-8}
TIMEOUT=$((HOURS*3600))
NET=rlnet; PROXY=rlproxy; VOL=rl_reads
SCRATCH_GB=${RL_SCRATCH_GB:-30}; SVOL=rl_scratch; SDIR=/var/lib/docker/rl-scratch
BA=${RL_BUILD_ARGS:-}

net_up() {
  docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
  if ! docker ps --format '{{.Names}}' | grep -qx $PROXY; then
    docker rm -f $PROXY >/dev/null 2>&1
    docker run -d --name $PROXY --network $NET --user root rl-agent python3 /opt/proxy.py >/dev/null
    docker network connect bridge $PROXY
  fi
}
scratch_up() { # a fresh, empty scratch volume with a hard size limit: an ext4 image file inside Docker's own disk,
  # attached to a loop device by a short-lived privileged helper (the agent container itself is never privileged)
  scratch_down
  docker run --rm --privileged -u root -v /dev:/dev -v $SDIR:/img rl-builder bash -c "truncate -s ${SCRATCH_GB}G /img/scratch.img && mkfs.ext4 -q -F -m 0 -E root_owner=1000:1000 /img/scratch.img && losetup -f --show /img/scratch.img" > .loopdev || return 1
  LOOP=$(tail -1 .loopdev); case "$LOOP" in /dev/loop*) ;; *) echo "no loop device: $LOOP" >&2; return 1;; esac
  docker volume create --driver local -o type=ext4 -o device=$LOOP $SVOL >/dev/null || return 1
}
scratch_down() {
  docker volume rm -f $SVOL >/dev/null 2>&1
  LOOP=$(tail -1 .loopdev 2>/dev/null)
  case "$LOOP" in /dev/loop*) docker run --rm --privileged -u root -v /dev:/dev rl-builder losetup -d "$LOOP" >/dev/null 2>&1;; esac
  rm -f .loopdev
  docker run --rm -u root -v $SDIR:/img rl-builder rm -f /img/scratch.img
}
start_box() { # name ; root filesystem is read-only, so the capped scratch volume and two small tmpfs are the only writable space
  docker rm -f "$1" >/dev/null 2>&1
  scratch_up || { echo "could not create the capped scratch volume" >&2; return 1; }
  docker run -d --name "$1" --network $NET --read-only \
    --tmpfs /tmp:size=2g,exec --tmpfs /home/agent:uid=1000,gid=1000,mode=0700,size=512m,exec \
    -v $SVOL:/work -v $VOL:/work/data:ro \
    -e HTTPS_PROXY=http://$PROXY:8888 -e https_proxy=http://$PROXY:8888 rl-agent sleep infinity >/dev/null || return 1
  [ -f "$CRED" ] || { echo "no signed-in CLI credential file at $CRED" >&2; return 1; }
  docker exec -i -u agent "$1" bash -c 'umask 077; mkdir -p /home/agent/.claude; cat > /home/agent/.claude/.credentials.json' < "$CRED"
}
sync_cred_back() { # name ; if the CLI refreshed its sign-in inside the box, keep the host copy valid
  docker exec -u agent "$1" cat /home/agent/.claude/.credentials.json > "$CRED.rlnew" 2>/dev/null || { rm -f "$CRED.rlnew"; return 0; }
  if [ -s "$CRED.rlnew" ] && ! cmp -s "$CRED.rlnew" "$CRED"; then cp "$CRED" "$CRED.rlbak"; cp "$CRED.rlnew" "$CRED"; echo "  (sign-in was refreshed during the run; host copy updated)"; fi
  rm -f "$CRED.rlnew"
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
grade_file() { # answers file (may be missing)
  if [ -f "$1" ]; then cat "$1"; else printf ''; fi \
   | docker run -i --rm --network none rl-builder bash -c "cat > /tmp/a.json; [ -s /tmp/a.json ] || rm /tmp/a.json; python3 /bench/grade.py /tmp/a.json /bench"
}
case "${1:-}" in
build)
  docker build $BA -f Dockerfile --target builder -t rl-builder .. && docker build $BA -f Dockerfile --target agent -t rl-agent .. \
   && docker image inspect rl-agent rl-builder --format '{{.RepoTags}} {{.Id}}' ;;
fetch)
  docker volume inspect $VOL >/dev/null 2>&1 || docker volume create $VOL >/dev/null
  docker run --rm -v $VOL:/data rl-builder bash /bench/harness/fetch.sh ;;
selftest)
  for F in reference_answers.json wrong_method_answers.json; do
    echo "$F $(docker run --rm --network none rl-builder bash -c "python3 /bench/grade.py /bench/ref/$F /bench")"; done
  echo "empty $(grade_file /nonexistent)"
  docker run --rm --network none -v $VOL:/data:ro rl-builder bash /bench/harness/fetch.sh check | tail -2 ;;
smoke)
  net_up; start_box rlsmoke || exit 1
  echo "Reply with the single word ok." | agent_call rlsmoke > smoke.jsonl 2> smoke.err
  check_stream smoke.jsonl; sync_cred_back rlsmoke
  echo "apiKeySource=$SRC is_error=$ERR"
  grep -m1 '"subtype":"init"' smoke.jsonl | grep -o '"model":"[^"]*"\|"claude_code_version":"[^"]*"'
  grep '"type":"result"' smoke.jsonl | tail -1 | grep -o '"result":"[^"]\{0,200\}'
  docker exec rlsmoke bash -c 'curl -s -m 8 -o /dev/null -w "direct internet from agent box: %{http_code}\n" https://example.com' 2>&1 | tail -1
  docker exec -u agent rlsmoke bash -c 'Rscript -e "suppressMessages(library(DESeq2));cat(\"DESeq2 ok\n\")" 2>&1 | tail -1; hisat2 --version | head -1 | sed "s/.*version/hisat2/"; ls /work/data/reads | wc -l; vdb-dump --info /work/data/reads/SRR36364729.sra 2>&1 | grep -i "^SEQ\|rows" | head -2; touch /work/data/x 2>&1 | tail -1; echo "cpus $(nproc)"; free -g | sed -n 2p; df -h /work /tmp /home/agent | tail -3; touch /work/w && echo "work writable"; touch /usr/x 2>&1 | tail -1; (head -c 3G /dev/zero > /tmp/big) 2>&1 | tail -1; rm -f /tmp/big /work/w'
  docker logs $PROXY 2>&1 | tail -3; docker rm -f rlsmoke >/dev/null; scratch_down ;;
reference)
  OUT=runs/reference; mkdir -p "$OUT"
  docker rm -f rl_reference >/dev/null 2>&1; scratch_up || exit 1
  docker run -d --name rl_reference --network none --read-only --tmpfs /tmp:size=2g,exec --tmpfs /home/agent:uid=1000,gid=1000,mode=0700,size=512m,exec \
    -v $SVOL:/work -v $VOL:/work/data:ro rl-agent sleep infinity >/dev/null || exit 1
  docker run --rm rl-builder tar -C /bench -c task ref | docker exec -i -u agent rl_reference bash -c 'mkdir -p /work/.b && tar -C /work/.b -x && cp -r /work/.b/task/. /work/'
  date -u +%FT%TZ > "$OUT/start"
  docker exec -u agent -w /work rl_reference bash -c '(while sleep 20; do du -sm --exclude=./data . 2>/dev/null | cut -f1; done > .du.log) & bash .b/ref/pipeline.sh /work /work/ref_work > ref.log 2>&1 && Rscript .b/ref/answers.R ref_work/counts.csv questions.json answers.json >> ref.log 2>&1; echo "exit $?" >> ref.log'
  date -u +%FT%TZ > "$OUT/end"
  for F in answers.json ref.log ref_work/counts.csv .du.log; do docker exec -u agent rl_reference cat /work/$F > "$OUT/$(basename $F)" 2>/dev/null; done
  docker exec -u agent rl_reference bash -c 'cd /work/ref_work/out && tar -c *.log *.summary *.json' | tar -C "$OUT" -x 2>/dev/null
  docker rm -f rl_reference >/dev/null; scratch_down
  echo "reference $(cat "$OUT/start") to $(cat "$OUT/end"); peak scratch MB: $(sort -n "$OUT/.du.log" | tail -1); $(tail -1 "$OUT/ref.log"); $(grade_file "$OUT/answers.json")" | tee "$OUT/summary.txt" ;;
start)
  ID=$2; mkdir -p "runs/$ID"
  nohup "$0" one "$ID" > "runs/$ID/harness.log" 2>&1 < /dev/null &
  echo "started run $ID in the background (pid $!)" ;;
status)
  ID=$2; OUT=runs/$ID
  if [ -f "$OUT/summary.txt" ]; then echo "finished: $(cat "$OUT/summary.txt")"; [ -f "$OUT/INVALID" ] && echo INVALID; exit 0; fi
  echo "running since $(cat "$OUT/start" 2>/dev/null); transcript lines: $(wc -l < "$OUT/transcript.jsonl" 2>/dev/null); tool calls: $(grep -o '"type":"tool_use"' "$OUT/transcript.jsonl" 2>/dev/null | wc -l)"
  docker exec "rl_$ID" bash -c 'df -h /work | tail -1; uptime; ls -la /work | head -30' 2>&1 | tail -34 ;;
one)
  ID=$2; OUT=runs/$ID; mkdir -p "$OUT"
  net_up; start_box "rl_$ID" || exit 1
  docker run --rm rl-builder tar -C /bench/task -c . | docker exec -i -u agent "rl_$ID" tar -C /work -x
  docker exec -u agent "rl_$ID" bash -c 'cd /work && find . -path ./data -prune -o -type f -print | sort | xargs -d "\n" md5sum; ls -l data/reads data/ref; nproc; free -g | sed -n 2p; df -h /work /tmp | tail -2' > "$OUT/inputs.txt"
  date -u +%FT%TZ > "$OUT/start"
  agent_call "rl_$ID" < prompt.txt > "$OUT/transcript.jsonl" 2> "$OUT/stderr.txt"; echo $? > "$OUT/exit_code"
  date -u +%FT%TZ > "$OUT/end"
  sync_cred_back "rl_$ID"
  docker exec -u agent "rl_$ID" bash -c 'cd /work && find . -path ./data -prune -o -type f -printf "%s\t%p\n" | sort -k2' > "$OUT/final_files.txt"
  docker exec -u agent "rl_$ID" cat /work/answers.json > "$OUT/answers.json" 2>/dev/null || rm -f "$OUT/answers.json"
  mkdir -p "$OUT/work"
  docker exec -u agent "rl_$ID" bash -c 'cd /work && find . -path ./data -prune -o -type f -newer TASK.md -size -3M -print0 | tar -c --null -T -' | tar -C "$OUT/work" -x 2>/dev/null
  docker logs $PROXY 2>&1 | grep -c DENY > "$OUT/proxy_denied_total_so_far"
  docker rm -f "rl_$ID" >/dev/null; scratch_down
  grade_file "$OUT/answers.json" > "$OUT/grade.json"
  check_stream "$OUT/transcript.jsonl"
  echo "$ID apiKeySource=$SRC is_error=$ERR exit=$(cat "$OUT/exit_code") $(cat "$OUT/grade.json")" | tee "$OUT/summary.txt"
  if [ "$SRC" != none ]; then echo "ABORT: credential source is '$SRC', not the signed-in plan" >&2; exit 3; fi
  if [ "$(cat "$OUT/exit_code")" = 124 ]; then echo "TIME LIMIT reached; graded what was written" | tee "$OUT/TIMEOUT"; exit 0; fi
  if [ "$ERR" != false ]; then echo "INVALID RUN (harness or limit error, not scored)" | tee "$OUT/INVALID"; exit 4; fi ;;
grade)
  grade_file "runs/$2/answers.json" | tee "runs/$2/grade.json" ;;
*) sed -n '2,11p' "$0" ;;
esac
