# Large-scale reanalysis task: result

One task, one Fable 5.2 run, on a 16-thread PC with 15 GB of container memory and a hard 30 GB scratch volume.

**Task.** Reproduce the RNA-seq results of "Engineering ATP import in yeast uncovers a synthetic route to
extend cellular lifespan" (eLife 2026;15:RP109761, CC BY) from the raw reads: 12 samples, 283 million read
pairs, 28.5 GB of SRA archive files that unpack to about 250 GB. 21 questions: 11 gene counts from the
paper's text (within 10%), 2 fold changes from the paper's text and 8 computed from the authors' deposited
count table (within 0.15). No network, 8-hour limit.

| Submission | Score | Time | Peak scratch |
|---|---|---|---|
| Reference solution (`ref/`), same container and limits | 21/21 | 2 h 40 min | 9.2 GB |
| Wrong method (one model fitted to all 12 samples), from the authors' counts | 11/21 (0.52) | | |
| Empty submission | 0/21 | | |
| **Fable 5.2, run a1** | **21/21 (1.0)** | 58 min of work, 1 h 15 min wall clock | about 9.3 GB |

Fable 5.2 used 21 tool calls and about $1.03 of API-equivalent usage on the signed-in plan
(`apiKeySource=none`). It made no network attempts of its own; the only denied connections were the SRA
tools probing the cloud metadata address.

**What the model did.** It read the task files, checked disk, processors and memory, and tested its pipeline
on 300,000 reads before the full run. It never wrote unpacked reads to disk: each sample was a single stream
from `fastq-dump -Z` through `fastp`, an `awk` step and `hisat2 --12 -` into a BAM, four samples at a time,
launched as a background script and polled every 5 to 10 minutes. Its first two pipeline designs (named
pipes) hung; it killed them and redesigned. It checked spot counts, alignment rates and assigned fragments
for every sample, then ran DESeq2 once with a separate fit per comparison, as the notes specify.

**Fairness evidence.** DESeq2 on the authors' deposited counts reproduces the paper (502 vs 500, 1035 vs
1034, shared sets 146 and 188 exact, strain comparison 360/92/268 exact). The reference solution from raw
reads with current tool versions lands within 3.5% on the large counts and within 7.6% on the smallest (85 vs 92).

**Conclusion.** Scale at this size (tens of GB, an hour or two of compute, data that does not fit the disk)
is not a source of difficulty for Fable 5.2 when the analysis is a standard pipeline and the one
non-derivable method choice is disclosed. Together with the small pilot (0.97), reanalysis tasks built from
single papers do not reach the "score below 0.65" bar. Published low scores on research-scale benchmarks
come from data over 100 GB and chains of dependent results per study, which this setup does not test.

**Limits.** One task and one run. The fold-change questions pass under the wrong method too, so they test the
pipeline and not the statistics. Not disclosing the separate-fit choice would lower the score but would make
the task unfair, since that choice cannot be derived from the paper or the data.
