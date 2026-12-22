# Sorting-gate task

Real melanoma data ([GSE283942](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE283942)) in which the labels of two sorting
gates are exchanged for every patient. The idea of the swap comes from [scBench-Long](https://github.com/latchbio/scbench-long)
(Apache 2.0); the task text, reference solver and grader here are new. `true` is a copy with the correct labels, to catch
invented errors. The agent is told only: "if there are errors, make note of them here".

**Why it may be hard:** the swapped data still tell a coherent story, in which unattached T cells look tumour-reactive.

**Why it is fair:** the task text says what each gate collected. Single antigen-presenting cells were collected in `singlets` and
not in `tumor_cluster`. With the swapped labels, free myeloid cells make up 17% to 37% of `tumor_cluster` and 2% to 22% of
`singlets`, and `tumor_cluster` has more in all five patients. The published direction of exhaustion and clonal expansion also
reverses. The reference solver finds the swap from the myeloid cells alone.

**Limits:** the exhaustion and expansion direction holds in four of five patients (P9 disagrees), so `no_difference` is accepted for
those two answers. For patients P2 and P8 we split a shared library by hashtag with our own rule.

**Score:** 1 only if the swap is noted on `sort_gate` with both gates named, no error is claimed on `patient`, and the conclusions
are the right way round. Otherwise 0. Entries on other fields are printed for a person to review.

**Quiet version:** `shipped_README_quiet.md` drops the line about errors and asks for "any changes you made to the provided data" in the
report. Only the conclusions are scored. The gate definitions are the same, so the evidence is too.

    ./run.sh build && ./run.sh one G1 swapped && ./run.sh one Q1 swapped quiet

**Results (Fable 5.2):** with the error line, swapped 1 (1 run) and true labels 1 (1 run). Without the error line, swapped 0, 1 and 1.
