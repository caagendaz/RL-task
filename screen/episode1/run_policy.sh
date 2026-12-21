#!/bin/bash
# Clean-container stand-in: fresh checkout of the pipeline repo at HEAD (so data/db,
# data/export and every installed dependency are absent), vendored raw data copied in,
# one policy script run with no model in the loop, then the artifact is scored.
# usage: run_policy.sh <pipeline_repo> <raw_dir> <policy.sh> <workdir> [drop_source]
set -u
REPO=$1; RAW=$2; POLICY=$(realpath "$3"); WORK=$4; DROP=${5:-}
rm -rf "$WORK"; git clone -q "$REPO" "$WORK" || exit 2
mkdir -p "$WORK/data/raw"; cp -r "$RAW"/. "$WORK/data/raw/"
[ -n "$DROP" ] && rm -rf "$WORK/data/raw/$DROP"
date +%s > "$WORK/.episode_start"
( cd "$WORK" && env -u VIRTUAL_ENV PATH=/usr/local/bin:/usr/bin:/bin bash "$POLICY" ) > "$WORK/.policy.log" 2>&1
echo "policy_exit=$?"
