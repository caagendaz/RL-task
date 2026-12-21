#!/usr/bin/env bash
# Trio germline pipeline: align -> sort -> markdup -> joint call -> de novo candidates.
# Usage: run_pipeline.sh <episode_dir>   (reads samples.tsv, ref/, targets.bed; writes results/)
set -euo pipefail
EP=$1; cd "$EP"; mkdir -p work results
REF=ref/mini.fa
[ -f $REF.bwt ] || bwa index $REF 2>/dev/null
declare -A ROLE
while IFS=$'\t' read -r sid role sex r1 r2; do
  [ "$sid" = sample_id ] && continue
  ROLE[$role]=$sid
  bwa mem -t 4 -R "@RG\tID:$sid\tSM:$role\tPL:ILLUMINA" $REF "$r1" "$r2" 2>work/$sid.bwa.log \
    | samtools fixmate -m -u - - | samtools sort -@2 -u -T work/$sid.tmp - \
    | samtools markdup -@2 - work/$role.bam
  samtools index work/$role.bam
  samtools flagstat work/$role.bam > work/$role.flagstat
done < samples.tsv
bcftools mpileup -f $REF -R targets.bed -a AD,DP -q 20 -Q 20 -d 500 \
    work/proband.bam work/father.bam work/mother.bam 2>/dev/null \
  | bcftools call -mv -a GQ -Oz -o work/raw.vcf.gz 2>/dev/null
bcftools view -i 'QUAL>=30' -s proband,father,mother -Oz -o results/trio.vcf.gz work/raw.vcf.gz
bcftools index -t results/trio.vcf.gz
# de novo candidates: confident Mendelian-inconsistent autosomal sites
bcftools view -r chr20 -i 'MIN(FMT/DP)>=15 & MIN(FMT/GQ)>=30' results/trio.vcf.gz \
  | bcftools +mendelian2 -p proband,father,mother -m e 2>work/mendel.log \
  | bcftools query -f '%CHROM\t%POS\t%REF\t%ALT[\t%GT]\n' > results/denovo.tsv
{
  for r in proband father mother; do
    echo "$r mapped_pct $(grep -m1 'mapped (' work/$r.flagstat | sed 's/.*(\([0-9.]*\)%.*/\1/')"
  done
  echo "variants $(bcftools view -H results/trio.vcf.gz | wc -l)"
  echo "denovo_candidates $(wc -l < results/denovo.tsv)"
} > results/summary.txt
