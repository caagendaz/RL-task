#!/usr/bin/env bash
# Cell families with a picture every 30 minutes, pictures only. Uses the images and the run procedure of ../colony-pics.
#   ./run.sh build                       make the data and run the self-test (Docker volume cg-vol)
#   ./run.sh one <run_id>  one Fable run at max effort (CI_EFFORT changes it); outputs under runs/<run_id>/
#   ./run.sh grade <run_id>              ./run.sh resume <run_id>
set -uo pipefail
export MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'
cd "$(dirname "$0")"; export CI_HERE="$PWD" CI_VOL=cg-vol CI_EFFORT="${CI_EFFORT:-max}"
[ "${1:-}" = build ] || exec bash ../colony-pics/run.sh "$@"
docker build --target base -t cl-base - < ../colony-pics/Dockerfile && docker build --target agent -t cl-agent - < ../colony-pics/Dockerfile || exit 1
docker run --rm --user root -v cg-vol:/v pt-base bash -c 'find /v -mindepth 1 -delete'
tar -c -C .. colony-gap30/{build_gap30,grade,selftest,trace_growth}.py colony-gap30/key.json colony-pics/{build,solve_pictures}.py colony-screen/build_variant.py | docker run -i --rm --user root -v cg-vol:/v cl-base bash -c '
  set -e; mkdir /c && cd /c && tar -x && cd colony-gap30 && python3 build_gap30.py /v/data /tmp/key.json && cmp /tmp/key.json key.json && chmod -R a+rX /v && OMP_NUM_THREADS=1 python3 selftest.py /v/data'
