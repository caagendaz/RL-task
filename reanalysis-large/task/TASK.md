# Reproduce a published RNA-seq analysis from the raw reads

You are given the raw sequencing reads of a published yeast RNA-seq experiment and the methods
text of its paper. The paper's results are withheld. Reproduce the quantities listed in
`questions.json`, starting from the raw reads.

Files here:
- `paper_methods.md`: the paper's description of the experiment and of the RNA-seq analysis.
- `notes.md`: facts about the authors' analysis that are not in the paper and cannot be worked
  out from the data. Where the notes and the paper differ, follow the notes.
- `samples.tsv`: the 12 samples, their strain, treatment and replicate, and the read file of each.
- `data/reads/`: one file per sample, exactly as served by the NCBI Sequence Read Archive
  (12 files, 28.5 GB in total, 283 million read pairs). Read-only.
- `data/ref/genome.fa` and `data/ref/genes.gtf`: the Ensembl R64-1-1 reference genome and gene
  annotation named in the paper. Read-only.
- `questions.json`: the quantities to report. Each has an `id`, a `question`, a `unit` and the
  `tolerance` that will be applied.

The authors' processed files (count tables, lists of differentially expressed genes) are not
included, and you have no network access. Everything has to be computed here.

Write `answers.json` in this directory: one JSON object mapping every question id to a number.
Report full precision, not rounded values. Leave out an id only if you cannot compute it.

Scoring: an answer counts if it is within the tolerance shown for that question, measured against
the published value. Tolerances are wide enough for differences between software versions and
narrow enough that a different method misses. Your score is the fraction of questions answered
correctly. You have one attempt and no checker.

Working conditions:
- Installed: sra-tools 3.4, fastp 1.4, HISAT2 2.2.3, samtools 1.25, Subread/featureCounts 2.1.1,
  R 4.4 with DESeq2 1.46, Python 3 with numpy, pandas and scipy. Newer versions than the paper's
  are expected and allowed for.
- This directory, `/work`, is a 30 GB scratch volume and the only large writable space. `/tmp`
  holds 2 GB and the rest of the file system is read-only. `df -h /work` shows the real limit.
  Check memory and processor count yourself. Plan before you unpack anything: the reads are large.
- You have 8 hours of wall-clock time in total, after which the session is stopped and
  whatever `answers.json` exists is graded.
