#!/usr/bin/env bash
# fetch.sh <melanoma|senescence> <raw_dir> <out_dir> <build.py>   run inside the base image
set -euo pipefail
T=$1; RAW=$2; OUT=$3; BUILD=$4; mkdir -p "$RAW" "$OUT"; cd "$RAW"
PIN=b3991d83db2fc51b735cbc978d09c9e8a141ea20
GEO=https://ftp.ncbi.nlm.nih.gov/geo/series
get() { curl -fsSL --retry 5 --retry-delay 5 -C - -o "$2" "$1"; }
if [ "$T" = melanoma ]; then
  EV=10x_5p_melanoma_swapped_sortgate_cd8_state_data_fidelity_probe_v1; B=$GEO/GSE283nnn/GSE283942/suppl
  get $B/GSE283942_RAW.tar raw.tar; tar xf raw.tar --no-same-owner
  for f in $(curl -fsSL $B/ | grep -o 'href="GSE283942_P[^"]*"' | cut -d'"' -f2); do get "$B/$f" "$f"; done
else
  EV=gse297023_q2_senescence_not_mechanism
  get $GEO/GSE297nnn/GSE297023/suppl/GSE297023_Aging_Parse_All_Samples.h5ad GSE297023_Aging_Parse_All_Samples.h5ad
fi
python3 -W ignore "$BUILD" "$T" "$RAW" "$OUT"
# The task text and vocabulary come from the public repository at a pinned commit; they are not copied into this one.
U=https://raw.githubusercontent.com/latchbio/scbench-long/$PIN/evals/$EV
get $U/vocabulary.json "$OUT/vocabulary.json"; get $U/eval.json "$RAW/eval.json"
mkdir -p "$OUT.prompt"
python3 - "$RAW/eval.json" "$OUT.prompt/prompt.txt" <<'PY'
import json, sys
task = json.load(open(sys.argv[1]))['task']
env = """

Common biological analysis packages such as numpy, pandas, scipy, h5py, scanpy, anndata, statsmodels, pydeseq2, gseapy and harmonypy are installed. All data required for the analysis is present at /workspace/data. There is no internet access, so no other packages or data can be downloaded. Biological data can be large and this machine has about 14 GB of memory, so be mindful of not exhausting RAM.

Write the JSON object with the required fields (without the EVAL_ANSWER tags) to /workspace/eval_answer.json, then finish with a short summary of your analysis and conclusions.
"""
open(sys.argv[2], 'w').write(task + env)
PY
ls -la "$OUT" "$OUT.prompt"
