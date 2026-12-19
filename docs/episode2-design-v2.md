# Episode 2, second attempt: recovery yield

The first shape — "extend the pipeline and keep every invariant" — is withdrawn.
Its score would have been binary, because invariants are gates, so a measured run
would have told us nothing about difficulty. The red team's gates-versus-metric
point is the reason; see `docs/red-team-notes.md`.

## The two requirements, which bind against each other
1. **Gates exclude wrong artifacts** and are all-or-nothing, because a wrong row
   count is wrong.
2. **The degree-varying quantity must not be a predictive accuracy.** A reward that
   is an accuracy is a prediction task wearing a reward function, and the universal
   shortcut takes it: fit several standard model classes, select by CV, use no domain
   knowledge. That is screening condition 4 and it killed designs already.

Satisfying both is most of the design difficulty. The metric has to vary by degree,
carry a measured spread, and not be an accuracy.

## The quantity: recovery yield
**How much of the recoverable tRNA-overlapping variation in the source files the
agent's pipeline actually recovers.** Retrieval, not fitting. It is a property of the
artifact, not of a model fit on it, and it is graded rather than gated.

Why this repo supplies it honestly:

- ClinVar's nuclear tRNA variants are found **only by HGNC gene symbol**. The parser's
  regex is `^TR([A-Z])-([ACGTN]{3})\d+-\d+$` (`clinvar_parser.py:43`), which yields
  about **one** variant. ClinVar files most nuclear tRNA variation under an
  **overlapping** gene symbol, so symbol matching misses it. Interval overlap against
  the GtRNAdb BED (619 tRNAs, BED12) recovers it.
- The parsers increment `_skipped_count` rather than raising, by the repo's own
  convention, so recovery loss is silent everywhere by design.
- mt rows additionally need rCRS coordinates and strand handling: 8 of the 22 mt-tRNA
  genes are on the minus strand, so a recovery pass that ignores strand produces rows
  that pass every count gate and carry the wrong allele.

**The ceiling is computed inside the environment**, not supplied: interval overlap of
the source files against the BED is mechanical, both inputs are present, and a perfect
policy reaches 1.0. That is the fairness condition "information present in the
environment", satisfied by construction rather than asserted.

**Spread** comes from the per-gene and per-source decomposition of the same run — 22
mt genes plus the nuclear set — so the metric carries its own variance without us
choosing anything.

## What is honest about its difficulty, and what is not
The *approach* is documented: `CLAUDE.md` lines 142–144 say in as many words that
filtering nuclear rows by BED intervals instead of by symbol would catch what symbol
matching misses. So recall gets the agent the strategy. On PaperBenchX's evidence that
is not fatal — all 93 of their targets are published and models still sit near 59%
partial — because recalling an approach is not executing it. But it must be stated
plainly rather than counted as hardness, and it means **episode 2's difficulty rests
entirely on execution**: strand, coordinate convention, interval arithmetic, and the
silent-loss convention.

## Not yet measured
Recovery yield cannot be measured from this container: the GtRNAdb BED and MitoMap are
both 403 here, which is the same vendoring argument from the other side. The ceiling,
the honest-policy yield and the spread all need the vendored image before any number
exists. **No predicted value is offered**, per the project's record of being wrong by
about 0.4 every time it predicted instead of measuring.

## If this fails too
If the only degree-varying quantity that survives turns out to be a CV metric, that is
evidence the artifact-shaped framing is wrong for episode 2, not a reason to relax
condition 4. It should be reported as a finding.

## The ceiling is a choice, and the choice is published

The red team attacked the "mechanical ceiling" claim and it does not survive as
stated. `docs/red-team-ceiling-attack.md` has the five conventions with line
references; I verified the three load-bearing ones against `vcf_parser.py` directly:

- **`_lookup_trna_region` tests POS alone** (`vcf_parser.py:318`:
  `interval["start"] <= pos <= interval["end"]`) — a point, not the variant's span. So
  **indel normalisation decides membership at both edges.** Left-anchored VCF indels
  carry POS at the base before the event, so an insertion at a tRNA's first base has
  POS equal to `chromStart`, and the `int(start) + 1` BED-to-1-based conversion
  (`:346`) puts it outside the gene; right-aligned, the same variant is inside. Yield
  lost to that is not a capability, and it is invisible in the aggregate.
- **The loop returns on the first containing interval** (`:319`), so a variant inside
  two overlapping loci is attributed by BED file order. The total is unaffected — but
  the per-gene decomposition is my spread source, so **the assignment rule must be
  fixed before any spread is quoted.**
- **`load_trna_bed` drops every non-chrM interval before reading the BED** (`:331`), so
  the 22 mt genes come from the curated `MT_TRNA_GENE_MAP` and the nuclear set from the
  BED. **Two sources define the ceiling, not one.**

**The remedy is not to define the edges correctly**, because there is no correct answer
at the edges. It is to **state the predicate publicly and in full**: edge conventions
public, only tolerances private. That is the opposite split from the metric and it is
the right way round — an agent that loses yield to a defensible convention it was never
told is being graded on a hidden tolerance.

**Then measure the ceiling's sensitivity** across the five alternatives. If the yield
ordering holds, the choice does not bind, which is itself a result. If the ceiling
moves materially, withdraw the mechanical claim rather than patch it. This needs the
vendored image; it cannot be run from here.

What survives unchanged: computing the ceiling **inside** the environment is what holds
a perfect policy at 1.0, and that is still sound.

## Measured: the nuclear denominator is ~30, and episode 2 is dead

The red team named the one cheap result that could kill the episode outright — how many
ClinVar GRCh38 rows actually fall inside nuclear tRNA intervals. I measured it.

**Method.** GtRNAdb 403s here, so nuclear tRNA coordinates came from the RefSeq GRCh38
annotation (`ftp.ncbi.nlm.nih.gov`, `GRCh38_latest_genomic.gff.gz`), which is
tRNAscan-SE-derived like GtRNAdb's: **691 tRNA features, 669 nuclear**, against
GtRNAdb's 619.

*Why not GtRNAdb itself:* `gtrnadb.ucsc.edu` is 403 from this container, the same
network fact that motivates vendoring. The substitution is safe for this verdict, and
the reason should be stated rather than assumed: the two sources differ by about 8% in
interval count, and an 8% difference in intervals cannot move a denominator of 30 into
the thousands. The conclusion turns on that gap, not on the exact count. Anyone
rebuilding this should still use GtRNAdb, because the *parser* is written against it. Then an interval join against the full `variant_summary.txt.gz`
(460 MB), GRCh38 rows only, chrM excluded: **4,541,461 nuclear rows scanned**.

**Result.**

| Quantity | Count |
|---|---|
| Rows overlapping a nuclear tRNA interval | 1,401 |
| Rows matched by the parser's HGNC symbol regex | 48 (32 of them also overlap) |
| Distinct tRNA genes hit | 127 |

At first reading that is the good outcome: 1,401 against 48 is a 29-fold headroom, and
the documented caveat is real. **It does not survive a look at what the 1,401 are.**

| Variant type | Count | | Span | Count |
|---|---|---|---|---|
| copy number gain | 694 | | >100 kb | 1,347 |
| copy number loss | 593 | | 1 kb–100 kb | 24 |
| Deletion / Duplication | 79 | | **≤50 bp** | **30** |
| single nucleotide variant | 29 | | | |

**1,347 of the 1,401 are CNVs over 100 kb that merely span the tRNA**, mostly
chromosomal gains and losses annotated Pathogenic for reasons that have nothing to do
with tRNA. The small-variant denominator — the one the featurizer and the whole
project are about — is **30 rows, 29 of them SNVs**.

**So yield is a small-denominator statistic**, exactly the case the red team predicted
kills it: a denominator of 30 moves in 3.3-point steps, so two policies differing by a
single recovered variant look like a 3.3-point capability gap, and per-replicate spread
swamps any difference between them. That is the Doyle-grid failure (SD 0.48–0.71) in a
new denominator.

**Episode 2 as recovery yield is withdrawn.** Not repaired: pooling the CNVs back in to
grow the denominator is precisely the move the red team warned against, since it hides
a no-headroom metric inside a small-denominator one and returns a number that looks
stable and means nothing. Pooling the mt half in does the same, and the mt half has
near-zero headroom anyway because `MT_TRNA_GENE_MAP` is complete by construction.

**What this cost and what it bought.** Two downloads and two joins, no model calls, and
it killed a design before any environment was built around it. It is also a real result
for the target repo: the documented "BED intervals would catch more" caveat is true in
row count and false in substance — the extra rows are CNVs, so the nuclear tRNA
small-variant set in ClinVar is ~30, not "more than one in a useful sense".
