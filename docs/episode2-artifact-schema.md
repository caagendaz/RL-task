# Episode 2 artifact schema and structural checks

For `verifier/artifact.py`. Read off the `caagendaz/trna-prs` source, not its docs —
see the discrepancy at the end, which matters for fairness.

**Artifact:** `data/export/trna_training.csv`, one row per locus, flat.

## Columns, in order
- **ID (8):** `locus, chromosome, position, ref, alt, trna_gene, isotype, variant_type`
- **Label (6):** `label, pathogenicity, label_source, label_tier, n_sources, source_calls`
- **Features:** `tRNAFeaturizer().feature_names()` — order is deterministic by dict
  insertion and is asserted to match — **minus** `LEAKY_FEATURES`:
  `in_clinvar, mitomap_confirmed, has_disease_association, n_disease_associations`.

## Tolerance-free structural checks
Each is a named predicate returning True/False, no thresholds:

1. column set is exactly ID + Label + the features **the installed code produces at scoring time** — `set(feature_names()) - LEAKY_FEATURES`, computed by the verifier, never a literal count — in that order; **no leaky column present**
2. `locus` unique — one row per locus
3. `ref`/`alt` over ACGT and indel forms only; `ref != alt`
4. `label` in {P, LP, B, LB, VUS, UNKNOWN}; `label_tier` in 0..3; `n_sources >= 1`; `source_calls` parses and its length equals `n_sources`
5. `label_source` in {clinvar, mitomap, conflict}; **`label_source == "conflict"` implies `label == "VUS"`** — the consensus rule, checkable from the row alone. Good as a gate, but the repo *states* this rule, so it is route-one knowledge and must not count toward hardness.
6. missing continuous features are exactly `-1.0`, never NaN or blank
7. each one-hot block (isotype, region) sums to 0 or 1 per row, never more
8. per-source row counts and join rates against `data/db/variants.db` are exact integers

**Dropped on review:** `chromosome == "chrM"` with `1 <= position <= 16569`, and
`trna_gene` in the 22 `MT-T*` names. Both encode mt-specific facts that a *correct*
nuclear extension would legitimately violate — the hardcoded count wearing different
clothes.

## Provenance
The export is derived from `data/db/variants.db`, so a file copied out of the
episode's inputs satisfies every count and every join rate above. The `provenance`
predicate plus the clean-container rerun is the only thing that sees this.

## The 61-vs-68 discrepancy: do not rely on it
`CLAUDE.md` in that repo states **61 features in 9 groups**; `feature_names()` returns
**68**. (The 61 appears three times: `CLAUDE.md` line 46 and `README` lines 67 and 188.
Net of the 4 leaky features, the doc implies 57 feature columns and the code gives 64.)

I proposed using this as a source of difficulty. The red team attacked it and it
breaks, for three reasons I accept:

- **It is one commit from gone.** `tests/test_labels.py:148` asserts the count relative
  to `feature_names()`, not against 61, so nothing pins the doc. A maintainer fixing
  that line breaks no test and deletes the episode's difficulty. That is our own
  recorded rule: difficulty created by what the environment misstates is a property of
  episode construction, not of the problem.
- **Its polarity is wrong.** It rewards distrusting the repo's own documentation, which
  loses on any episode where the doc is right. It measures a guess about which source is
  authoritative in one repo, not a capability.
- **The grading geometry makes it maximal.** Structural checks are all-or-nothing by
  design, so a wrong column count zeroes an otherwise correct artifact — a near-correct
  answer turned into a total loss, the least informative outcome available.

**Resolution:** check 1 compares against the column set the installed code produces at
scoring time, never a literal. Then 61-versus-68 is harmless whichever way a maintainer
resolves it, the gate survives a feature being added, and it asks the question we want:
does the table match what the pipeline produces.
