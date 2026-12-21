#!/usr/bin/env bash
# Reference solution, part 1: raw reads -> gene counts. One sample at a time so that scratch use
# stays near 25 GB. Usage: pipeline.sh <task_dir> <work_dir> [threads]
# Reads only the files the agent is given: <task_dir>/samples.tsv and <task_dir>/data/.
set -euo pipefail
TASK=$(realpath "$1"); W=$(realpath -m "$2"); T=${3:-$(nproc)}
mkdir -p "$W/fq" "$W/out" "$W/idx"; cd "$W"
[ -s idx/r64.1.ht2 ] || hisat2-build -q -p "$T" "$TASK/data/ref/genome.fa" idx/r64
tail -n +2 "$TASK/samples.tsv" | while IFS=$'\t' read -r S strain treat rep gsm run file pairs; do
  [ -s "out/$S.counts.txt" ] && continue
  fasterq-dump "$TASK/$file" -O fq -t fq/tmp -e "$T" --split-files -f >/dev/null
  fastp -i "fq/${run}_1.fastq" -I "fq/${run}_2.fastq" -o "fq/${run}_c1.fastq" -O "fq/${run}_c2.fastq" \
        -w "$T" -j "out/$S.fastp.json" -h /dev/null 2> "out/$S.fastp.log"
  rm "fq/${run}_1.fastq" "fq/${run}_2.fastq"
  hisat2 -p "$T" -x idx/r64 -1 "fq/${run}_c1.fastq" -2 "fq/${run}_c2.fastq" 2> "out/$S.hisat2.log" | samtools view -b -o "fq/$S.bam" -
  rm "fq/${run}_c1.fastq" "fq/${run}_c2.fastq"
  featureCounts -T "$T" -p --countReadPairs -t exon -g gene_id -s 0 -a "$TASK/data/ref/genes.gtf" -o "out/$S.counts.tmp" "fq/$S.bam" 2> "out/$S.fc.log"
  mv "out/$S.counts.tmp" "out/$S.counts.txt"; mv "out/$S.counts.tmp.summary" "out/$S.counts.summary"
  rm "fq/$S.bam"
done
python3 - "$W" <<'PY'
import sys, csv, os
w = sys.argv[1]; cols = {}
for i in range(1, 13):
    s = f"S{i:02d}"; rows = [r for r in csv.reader(open(f"{w}/out/{s}.counts.txt"), delimiter="\t") if not r[0].startswith("#")][1:]
    cols[s] = {r[0]: r[-1] for r in rows}
genes = list(cols["S01"])
with open(f"{w}/counts.csv", "w") as o:
    o.write("gene_id," + ",".join(cols) + "\n")
    for g in genes: o.write(g + "," + ",".join(cols[s][g] for s in cols) + "\n")
PY
echo "wrote $W/counts.csv"
