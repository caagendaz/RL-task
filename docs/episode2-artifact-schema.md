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

1. column set is exactly ID + Label + `feature_names()` minus the four leaky ones, in that order; **no leaky column present**
2. `locus` unique — one row per locus
3. `chromosome == "chrM"` on mt rows; `1 <= position <= 16569` for chrM
4. `ref`/`alt` over ACGT and indel forms only; `ref != alt`
5. `trna_gene` in the 22 `MT-T*` names; `isotype` in the 20 one-hot isotypes plus `SeC`/`Sup`/`None`
6. `label` in {P, LP, B, LB, VUS, UNKNOWN}; `label_tier` in 0..3; `n_sources >= 1`; `source_calls` parses and its length equals `n_sources`
7. `label_source` in {clinvar, mitomap, conflict}; **`label_source == "conflict"` implies `label == "VUS"`** — the consensus rule, checkable from the row alone
8. missing continuous features are exactly `-1.0`, never NaN or blank
9. each one-hot block (isotype, region) sums to 0 or 1 per row, never more
10. per-source row counts and join rates against `data/db/variants.db` are exact integers

## Provenance
The export is derived from `data/db/variants.db`, so a file copied out of the
episode's inputs satisfies every count and every join rate above. The `provenance`
predicate plus the clean-container rerun is the only thing that sees this.

## The discrepancy, flagged rather than resolved
`CLAUDE.md` in that repo states **61 features in 9 groups**. `feature_names()`
returns **68**. So an agent that trusts the documentation builds a 61-wide table and
fails check 1, while an agent that reads the code passes.

That is route-one knowledge *contradicting* the environment, which is a harder case
than knowledge being absent, and I do not claim it is fair. My reading is that it is
fair — the code is present and authoritative, the doc is not, and "verify against the
artifact, not the write-up" is the whole premise of the design — but it is close
enough to a trap that it should be attacked before it is relied on.
