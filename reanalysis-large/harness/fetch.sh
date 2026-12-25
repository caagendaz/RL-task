#!/usr/bin/env bash
# Runs inside the builder image with network access. Fills /data (a Docker volume) with the raw
# read files from the NCBI SRA public bucket on AWS and the Ensembl R64-1-1 reference from the
# AWS iGenomes mirror. Resumable. Usage: fetch.sh [check]
set -uo pipefail
mkdir -p /data/reads /data/ref /data/.state; bad=0
REFB=https://ngi-igenomes.s3.amazonaws.com/igenomes/Saccharomyces_cerevisiae/Ensembl/R64-1-1
getref() { # name url sha256
  if [ "$(sha256sum "/data/ref/$1" 2>/dev/null | cut -d' ' -f1)" != "$3" ]; then
    [ "${MODE:-}" = check ] || curl -fsS --retry 5 -o "/data/ref/$1" "$2"
    [ "$(sha256sum "/data/ref/$1" 2>/dev/null | cut -d' ' -f1)" = "$3" ] || { echo "BAD ref $1"; bad=1; }
  fi
}
MODE=${1:-}
getref genome.fa $REFB/Sequence/WholeGenomeFasta/genome.fa c0b7305c230b550c3d8ccc692df52338afc7a297b43d965868c285b98aa64ae1
getref genes.gtf $REFB/Annotation/Genes/genes.gtf 3a1e64b8f290127562612b47d6014bc6e4c130399da3e06ad062b268fd6d08fb
while read -r RUN BYTES; do
  F=/data/reads/$RUN.sra
  if [ "$(stat -c %s "$F" 2>/dev/null)" != "$BYTES" ] && [ "$MODE" != check ]; then
    echo "fetching $RUN ($BYTES bytes)"; curl -fsS --retry 8 --retry-all-errors -C - -o "$F" "https://sra-pub-run-odp.s3.amazonaws.com/sra/$RUN/$RUN"
  fi
  if [ "$(stat -c %s "$F" 2>/dev/null)" != "$BYTES" ]; then echo "BAD size $RUN"; bad=1; continue; fi
  if [ ! -f "/data/.state/$RUN.ok" ] && [ "$MODE" != check ]; then
    if vdb-validate "$F" >/dev/null 2>"/tmp/$RUN.val"; then touch "/data/.state/$RUN.ok"; else echo "BAD checksum $RUN"; tail -2 "/tmp/$RUN.val"; bad=1; fi
  fi
  [ -f "/data/.state/$RUN.ok" ] || { echo "not validated: $RUN"; bad=1; }
done < /bench/harness/reads.tsv
[ "$MODE" = check ] || chmod -R a+rX /data
du -sh /data/reads /data/ref | tr '\n' ' '; echo
[ $bad = 0 ] && echo "DATA OK" || { echo "DATA INCOMPLETE"; exit 1; }
