#!/bin/bash
# usage: run1.sh SRR [extra fastq-dump args]
set -euo pipefail
export HOME=/work/tmp
s=$1; shift
d=/work/out/$s; rm -rf $d; mkdir -p $d; cd $d
fastq-dump "$@" --split-spot --skip-technical -Z /work/data/reads/$s.sra 2>dump.log \
 | fastp --stdin --interleaved_in --stdout --adapter_sequence AGATCGGAAGAGCACACGTCTGAACTCCAGTCA --adapter_sequence_r2 AGATCGGAAGAGCGTCGTGTAGGGAAAGAGTGT -w 3 -j fastp.json -h fastp.html 2>fastp.log \
 | awk 'BEGIN{OFS="\t"} {n=NR%8} n==1{split($1,a," "); id=substr(a[1],2)} n==2{s1=$0} n==4{q1=$0} n==6{s2=$0} n==0{print id,s1,q1,s2,$0}' \
 | hisat2-align-s -p 4 -x /work/idx/g --12 - 2>hisat2.log | samtools view -b -o aln.bam -
featureCounts -p --countReadPairs -T 4 -a /work/data/ref/genes.gtf -o counts.txt aln.bam >fc.log 2>&1
rm aln.bam
touch done
