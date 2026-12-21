# Episode 2 against the pre-build screen: closed

2026-12-21. Settles the objection parked in `final/rl-episode-design.md`: that
"extend the pipeline and keep the invariants" may be fair but easy.

**Verdict: it is easy, and it does not get as far as being fair. The episode asks for
diligence, not judgement, and it is closed rather than sent for repeats.** The first
condition that catches it by measurement is **condition 2, denominator**. Condition 1
raises a warning before that, and conditions 4, 5, 7, 8 and 9 each fail it again
independently.

Everything below was measured against `caagendaz/trna-prs` at `bb32a43`, ClinVar
`variant_summary.txt.gz` dated 2026-12-15, and gnomAD v3.1 chrM. No model calls.
Scripts and raw outputs are in `docs/episode2-screen/`.

## What was and was not available

- **GtRNAdb intervals are the real ones this time.** The earlier count of 30 used
  RefSeq as a stand-in because `gtrnadb.ucsc.edu` is blocked. `trna-prs` commits the
  619 GtRNAdb hg38 genes with coordinates in
  `results/research/trna_annotations/trna_annotations.csv`, so the join here is against
  the source the parser is written for.
- **MitoMap and MitoTIP were not reachable** (`mitomap.org` is blocked), so the pipeline
  ran on ClinVar plus gnomAD, conservation and folding. That reproduces the recorded
  label set almost exactly, 376 labelled loci and 56 pathogenic against the recorded
  377 and 57, so fold numbers below are for the feature set without MitoTIP. No
  verdict here depends on the missing two files.

## The usable count, measured first

| Quantity | Count |
|---|---|
| ClinVar GRCh38 nuclear rows scanned | 4,645,202 |
| Rows overlapping one of the 619 GtRNAdb intervals | 1,902 |
| of which spanning over 100 kb (copy number gains and losses) | 1,842 |
| of which 1 kb to 100 kb | 29 |
| **of which 50 bp or less** | **31** (30 SNVs, 1 duplication) |
| Small rows the pipeline's own consensus rule labels | **5**, all benign or likely benign |
| Small rows labelled pathogenic | **0** (the one pathogenic call has no assertion criteria, tier 0) |
| tRNA genes those 31 rows fall in | 8, with 25 of the 31 in three tRNAs inside *CTC1* |
| Rows found by the parser's HGNC symbol regex | 18, of which **1** has usable alleles |

The earlier figure of 30 stands: 31 against real GtRNAdb coordinates and a newer
ClinVar. The documented caveat ("symbol matching yields ~1, intervals would catch
more") is exactly right at 1, and the "more" is 30 rows.

Two things the earlier measurement did not have. The **labelled** count is 5, not 31,
and it contains **no positive**, so a leave-one-gene-out fold cannot be computed on the
new source at all. And the mitochondrial side has no headroom to add: the unmodified
pipeline already ingests 666 mt-tRNA loci across all 22 genes.

## The nine conditions, in order

| # | Condition | Number | Result |
|---|---|---|---|
| 1 | Prior art | FeatureArc (arXiv 2610.37434): 73 feature-extension tasks graded by hidden fail-to-pass and pass-to-pass suites. Best first-stage pass rate **83.6%** (Claude Opus 5.5), pooled 62.7%; full-chain pass 49.3%. Episode 2 is one stage. | **Warning.** Above the 0.65 bar on the closest harness, but not our harness: theirs hands over an interface contract and Fable is not reported. |
| 2 | Denominator | **31** usable new rows, **5** labelled, **0** pathogenic; mt headroom **0**. As drafted the score is gates only, so it takes **2** values. | **Fails. First measured catch.** |
| 3 | Cost ratio | No call budget stated. One full evaluation is 78 s of ingest plus under a minute of export and folds; the test suite is 4.4 s. | Not applicable, which is a pass. |
| 4 | Artifact | The repo's `CLAUDE.md` names the extension in one sentence. A 20-line subclass doing what it says recovers **31 of 31** small rows. | **Fails.** The artifact is the answer key. |
| 5 | Scripted baseline, with the degenerate policy | **Do nothing**: every invariant holds (211 tests pass), fold change **0.000**. **Constant feature group**: fold change exactly **0.000** in all four configurations. Details below. | **Fails.** |
| 6 | Submodularity | **0** selection steps. | Not applicable. |
| 7 | Reference against naive | Real nuclear source minus do-nothing, on the fold: **+0.003, −0.021, −0.006, +0.001** against a spread of 0.013 to 0.030. | **Fails.** The gap's interval includes zero. |
| 8 | Variance | Measured here: repeated-CV SD **0.027, 0.030, 0.022, 0.013**. With a gates-only score at p ≈ 0.84 the per-run SD is **0.37**, so five repeats resolve the mean to **±0.32**. | **Fails** at the planned three to five repeats. About 50 would be needed for ±0.1. |
| 9 | Reward shape | Score values available: **2**. The only quantity that varies by degree is a held-out PR-AUC. "Does not collapse" needs a threshold. | **Fails** on two of three clauses. |

## Condition 5 in full, because it answers the objection

The scored decision is whether and how well to extend the pipeline, so the baseline
list has to contain extending it by nothing. Fold values are leave-one-gene-out PR-AUC
over 22 genes; the spread is the SD over ten repeats of the repo's own position-grouped
five-fold CV.

| Policy | Invariants | all/logreg | all/gbm | intrinsic/logreg | intrinsic/gbm |
|---|---|---|---|---|---|
| Do nothing | hold | 0.766 | 0.767 | 0.399 | 0.474 |
| Three constant columns | hold | +0.000 | +0.000 | +0.000 | +0.000 |
| Three noise columns (10 seeds, mean and range) | hold | −0.013 (−0.051 to +0.024) | +0.003 (−0.020 to +0.050) | −0.003 (−0.019 to +0.021) | −0.012 (−0.043 to +0.034) |
| Fifty noise columns (3 seeds, mean) | hold | −0.009 | −0.003 | −0.046 | −0.056 |
| The real nuclear source, 31 rows | hold | +0.003 | −0.021 | −0.006 | +0.001 |
| Spread (repeated-CV SD) | | 0.027 | 0.030 | 0.022 | 0.013 |

**The fold check cannot tell the real extension from no extension, from a constant, or
from noise.** Fifty columns of noise leave the headline fold where it was. So the
check that was meant to carry the episode's weight carries none, and what remains is
the gates.

The gates pass a pipeline that was never touched. Closing that needs a presence gate,
which means a private expected count for the new source, and that count is one integer
that a 20-line script reaches.

## Judgement or diligence

There is one judgement call in the episode: recognising that 1,871 of the 1,902
overlapping rows are large structural variants that merely span a tRNA and are not
tRNA variants. **The existing code makes that call for the agent.** Routed through the
repo's own ClinVar path, rows without VCF alleles hit the house-style
`_skipped_count`, which drops **1,869 of the 1,871**. Two remain, a 5.3 kb indel and a
9.2 kb deletion. The judgement content of the episode is two rows out of 1,902, and no
part of the score as drafted would see either.

Everything else is following the conventions section: subclass the parser, keep
coordinates 1-based, convert the BED start, do not raise on bad rows.

## What this closes and what it leaves

- **No repeats on episode 2.** A measured run would return a pass rate on a binary
  gate, with five repeats unable to separate 0.65 from 0.84.
- **A redesign on this repository inherits the denominator.** Any nuclear-source
  episode has 31 rows and no positive label; any feature-group episode is scored on a
  predictive accuracy, which condition 9 rules out, and the repo's own best feature
  group (RNA-FM, needing a GPU) moves the full-feature fold by +0.037 ± 0.015.
- **Episode 1 is untouched by any of this.** Its difficulty is the silent empty
  ingest, which does not depend on a new source existing.
- A by-product for `trna-prs`: ClinVar holds 31 small variants in nuclear tRNA genes,
  5 of them with a usable benign label and none with a usable pathogenic one.

## Reproducing

```
python docs/episode2-screen/measure.py variant_summary.txt.gz \
    <trna-prs>/results/research/trna_annotations/trna_annotations.csv <trna-prs> out.json
python docs/episode2-screen/tab.py out.json
# after scripts/ingest_all.py in a copy of trna-prs with data/raw/ populated:
python docs/episode2-screen/policies.py <trna-prs copy> <trna_annotations.csv> policies.json
```
