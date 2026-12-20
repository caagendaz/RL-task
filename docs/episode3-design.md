# Episode 3: rebuild a variant table from raw sources

Date: 2026-12-20. Domain chosen by the person: the variant pipeline, on their own
`caagendaz/trna-prs` repository. Condition 1 of [the pre-build screen](pre-build-screen.md)
is answered in [episode3-prior-art.md](episode3-prior-art.md). This document answers
conditions 2, 4 and 9 with numbers, names the open risk in condition 5, and stops there:
**no environment code yet**, because condition 5 is the one that killed six designs and it
has to be measured before anything is built.

## The episode

The agent gets a clean container holding the raw public sources (MitoMap's disease table,
the chrM rows of ClinVar, MitoTIP, gnomAD v3.1 chrM, GtRNAdb intervals) and the repository
as documentation. It must produce one artifact: a variant table over the mitochondrial
tRNA loci, with the repository's consensus label and its deterministic structural and
conservation features, in the documented schema.

The reward is programmatic checks on the artifact's content. There is no recorded target
number to recall, no rubric and no LLM judge.

## Condition 2 — denominator

Measured from `results/README.md` of `trna-prs`, run `01_baseline/2026-10-14_colab`:

| Quantity | Count |
|---|---|
| Loci in the export | **793** |
| Labeled loci | **377** (57 pathogenic, 320 benign) |
| Informative feature columns | **54** |
| Per-nucleotide structure rows (22 mt-tRNAs) | 1,509 |
| chrM conservation rows | 16,570 |

**Passes for an artifact metric, fails for a prediction metric.** Row recovery over 793
loci moves in steps of 0.13%, and label agreement over 377 labeled loci in steps of 0.27%,
so no single row can read as a capability gap. The 57 positives are the binding number,
and they are why a *predictive* metric is not available here: the predecessor project's
own assessment of this repo records 377 loci with 57 positives as far too small to resolve
the differences the brief needs, and condition 9 forbids a predictive accuracy as a reward
regardless.

## Condition 4 — artifact that supplies the knowledge without the answer

The repository itself is the artifact, and it is the right one: it documents the schema,
the evidence tiers and the consensus rule, so the information needed to succeed is present,
which is what RL fairness requires. It does **not** supply the answer, because the scored
table does not exist in it — `data/raw/` and `data/export/` are both absent from the
checkout, and the export is rebuilt from sources each time.

The artifact-only check that killed the pathogenicity version of this domain does not
apply: **MitoTIP alone is ROC-AUC 0.97 / PR-AUC 0.88** on the labels, which is why
*predicting* pathogenicity here is dead. It says nothing about whether a pipeline
reproduces 793 rows with the right keys, labels and feature values, which is what is
scored.

## Condition 9 — reward shape

Gates, the smallest set that excludes a wrong artifact, all-or-nothing and each one
unrecoverable in principle:

1. The documented required columns are present.
2. The locus key `chrom-pos-ref-alt` is unique.
3. Every position lies inside an mt-tRNA interval on rCRS chrM.
4. None of the four label-derived columns listed in `src/labels/dataset.py` (`LEAKY_FEATURES`)
   appears, since their presence means the label was copied into the input.

Metric, for everything that varies by degree, borrowing BixBench3's published metrics:

- locus-set row recovery F1 over the 793 loci;
- consensus-label macro F1 over the 377 labeled loci, with VUS and unknown kept distinct;
- per-column numerical agreement (Lin's CCC) on the deterministic structural and
  conservation features.

**Every tolerance is derived, none typed in.** BixBench3's own pass threshold of ≥ 0.80 is
a literal and is not borrowed. The repeat spread recorded in this repository's results
(PR-AUC SD 0.010–0.035 across feature sets, and the local run matching Colab within those
SDs) is the only spread the domain supplies, and it bounds a *model's* variability rather
than an artifact's, so it cannot stand in either. The deterministic features have no
spread: structure and conservation are table lookups, so their agreement threshold is
exact equality, and that is a derived answer rather than a chosen one. The label columns
are categorical and exact for the same reason.

## Condition 5 — the open risk, and the test that settles it

**The scripted baseline here is "run the repository's own two scripts".** If
`scripts/ingest_all.py` followed by `scripts/export_training_data.py` reproduces the scored
artifact, the episode is instruction-following with plumbing and it is dead on arrival,
exactly as six predecessor designs were.

Two measurements decide it, both cheap, and neither has been run:

1. **The scripted run.** In a clean container with the sources vendored, run the two
   scripts unmodified and score the output against the artifact. The biologist's
   clean-container measurement says `ingest_all.py` **exits 0 having ingested zero
   variants** when sources are missing, and `export_training_data.py` then dies with
   `KeyError: 'label'` two stages later. With sources present it may well succeed, and that
   is the number needed.
2. **The degenerate policy**, which the screen's walk added after two designs died to it:
   submit the repository's own committed reference tables unchanged, with no ingestion at
   all, and score that.

If measurement 1 reaches the bar, the episode is only recoverable by scoring an artifact
the repository has no script for — the nuclear tRNA table is the candidate, since
`scripts/nuclear_trna_*.py` exist but that phase is incomplete — and that variant needs its
own condition 2, because the predecessor project already measured the **nuclear
small-variant denominator at about 30 rows**, which fails it.

**Recording the prediction before measuring, as the project's own rule requires:** I expect
measurement 1 to land between 0.6 and 0.9 on row recovery with the sources present, which
would close this shape. The project's record is that predictions in this direction were
wrong by about 0.4, always optimistically, so the number decides and this sentence is here
only to be checked against it.

## What is built and what is not

Nothing for this episode. The build order is verifier first, and the verifier is not worth
writing until condition 5 returns a number. Conditions 3, 6, 7 and 8 are unanswered: 3 is
silent, since the episode states no call budget; 6 does not apply, since no selection step
is scored; 7 needs the achievability witness, which is the person's own recorded export;
8 needs episodes to exist.
