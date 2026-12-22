#!/usr/bin/env bash
# Download the public inputs for the pilot (about 1.2 GB) into $1. Checksums are pinned in expected_md5.txt.
set -euo pipefail
OUT=${1:-/data}; HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT/idat"; cd "$OUT"
G=https://ftp.ncbi.nlm.nih.gov/geo
get() { [ -s "$2" ] || curl -fsSL --retry 5 --retry-delay 3 -o "$2" "$1"; }
tail -n +2 "$HERE/base_metadata.tsv" | awk -F'\t' '$8=="True"{print $1"\t"$2"\t"$3}' | while IFS=$'\t' read -r gsm slide pos; do
  for ch in Grn Red; do f=${gsm}_${slide}_${pos}_${ch}.idat.gz; get "$G/samples/${gsm:0:7}nnn/$gsm/suppl/$f" "idat/$f"; done
done
get "$G/platforms/GPL13nnn/GPL13534/suppl/GPL13534_HumanMethylation450_15017482_v.1.1.csv.gz" manifest.csv.gz
get "$G/series/GSE35nnn/GSE35069/matrix/GSE35069_series_matrix.txt.gz" GSE35069_series_matrix.txt.gz
get "https://raw.githubusercontent.com/bio-learn/biolearn/master/biolearn/data/Horvath1.csv" Horvath1.csv
md5sum -c --quiet "$HERE/expected_md5.txt"
python3 "$HERE/build/cellref.py" GSE35069_series_matrix.txt.gz cell_reference_betas.tsv.gz
echo "data ok: $(ls idat | wc -l) IDAT files"
