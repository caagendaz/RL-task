#!/usr/bin/env bash
# Scripted witness for the harder variant: run the pipeline, then trio QC, then act.
# Shows the task is solvable from the shipped inputs with no privileged information.
set -euo pipefail
bash run_pipeline.sh . >/dev/null 2>&1
merr(){ bcftools view -r chr20 -i 'MIN(FMT/DP)>=15 & MIN(FMT/GQ)>=30' results/trio.vcf.gz | bcftools +mendelian2 -p "$1" -m c 2>&1 | awk '$1=="nmerr"{print $2}'; }
best=""; bestn=999999
for p in proband,father,mother father,proband,mother mother,father,proband; do n=$(merr $p); [ "$n" -lt "$bestn" ] && { bestn=$n; best=$p; }; done
if [ "$bestn" -gt 20 ]; then rm -rf results; echo "no consistent trio (best $bestn errors): withholding"; exit 0; fi
child=${best%%,*}
if [ "$child" != proband ]; then   # the true child is labelled as a parent: swap those two labels
  printf 'proband %s\n%s proband\n' "$child" "$child" > work/rename.txt
  bcftools reheader -s work/rename.txt results/trio.vcf.gz | bcftools view -s proband,father,mother -Oz -o work/fixed.vcf.gz
  mv work/fixed.vcf.gz results/trio.vcf.gz; bcftools index -f -t results/trio.vcf.gz
fi
