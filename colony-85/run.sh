#!/usr/bin/env bash
# The 20-minute films of ../colony-pics with an 85% mark. Uses its images, data (Docker volume ci-vol, from ../colony-pics/run.sh build) and run procedure.
#   ./run.sh one <run_id>  one Fable run at max effort (CI_EFFORT changes it); outputs under runs/<run_id>/
#   ./run.sh grade <run_id>              ./run.sh resume <run_id>
set -uo pipefail
cd "$(dirname "$0")"; export CI_HERE="$PWD" CI_VOL=ci-vol CI_EFFORT="${CI_EFFORT:-max}"
[ "${1:-}" != build ] || { echo "build the data with ../colony-pics/run.sh build" >&2; exit 2; }
exec bash ../colony-pics/run.sh "$@"
