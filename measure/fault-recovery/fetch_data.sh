#!/usr/bin/env bash
# Slice real GIAB reads (NIST HiSeq 2x148, GRCh38 novoalign BAMs) and the matching reference.
# Output: /data/raw/<ind>.R{1,2}.fq.gz and /data/ref/mini.fa. Deterministic given the public files.
set -euo pipefail
mkdir -p /data/raw /data/ref /data/bam
B=https://giab.s3.amazonaws.com/data
AJ=NHGRI_Illumina300X_AJtrio_novoalign_bams
declare -A URL=(
 [HG002]="$B/AshkenazimTrio/HG002_NA24385_son/NIST_HiSeq_HG002_Homogeneity-10953946/$AJ/HG002.GRCh38.60x.1.bam"
 [HG003]="$B/AshkenazimTrio/HG003_NA24149_father/NIST_HiSeq_HG003_Homogeneity-12389378/$AJ/HG003.GRCh38.60x.1.bam"
 [HG004]="$B/AshkenazimTrio/HG004_NA24143_mother/NIST_HiSeq_HG004_Homogeneity-14572558/$AJ/HG004.GRCh38.60x.1.bam"
 [HG001]="$B/NA12878/NIST_NA12878_HG001_HiSeq_300x/NHGRI_Illumina300X_novoalign_bams/HG001.GRCh38_full_plus_hs38d1_analysis_set_minus_alts.300x.bam"
)
cd /data/ref
samtools faidx https://1000genomes.s3.amazonaws.com/technical/reference/GRCh38_reference_genome/GRCh38_full_analysis_set_plus_decoy_hla.fa \
  chr20:9800001-10600000 chrX:19800001-20600000 | sed -E 's/^>(chr[0-9X]+):.*/>\1/' > mini.fa
rm -f ./*.fa.fai; samtools faidx mini.fa
cd /data/bam
for s in HG002 HG003 HG004 HG001; do
  samtools view -b -o $s.slice.bam "${URL[$s]}" chr20:10000000-10400000 chrX:20000000-20400000
  rm -f ./*.bai
  if [ $s = HG001 ]; then   # only a 300x BAM is published for HG001; subsample to trio-like depth
    samtools view -b -s 1.162 -o $s.bam $s.slice.bam
  else mv $s.slice.bam $s.bam; fi
  samtools collate -u -O $s.bam /data/bam/tmp.$s \
    | samtools fastq -F 0x900 -1 /data/raw/$s.R1.fq -2 /data/raw/$s.R2.fq -0 /dev/null -s /dev/null -n - 2>/dev/null
  gzip -n -4 -f /data/raw/$s.R1.fq /data/raw/$s.R2.fq
done
rm -rf /data/bam
md5sum /data/raw/*.gz /data/ref/mini.fa | tee /data/md5.txt
