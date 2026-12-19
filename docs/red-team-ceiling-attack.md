# Attack on episode 2's recovery-yield ceiling

Episode 2 v2 scores *recovery yield*: what fraction of the recoverable
tRNA-overlapping variation in the source files the pipeline actually recovers.
The design argues the ceiling is mechanical — overlap of the source files against
the GtRNAdb BED, both inputs present — and therefore not a choice of ours.

**It is a choice, and the disguise is that the choice was already made by whoever
wrote `vcf_parser.py` rather than by us.** Read off that code, the overlap
predicate fixes five conventions, each defensible either way:

| Convention | What the code does | The defensible alternative |
|---|---|---|
| What overlaps | `_lookup_trna_region(chrom, pos)` tests the variant's **POS alone** (`vcf_parser.py:303-319`), a point against an interval | the variant's **span** — a deletion that removes the acceptor stem but starts upstream does not overlap under point containment |
| BED12 blocks | ignored — `load_trna_bed` reads `parts[:6]` only, so the interval is `chromStart..chromEnd` and **introns are inside the gene** | block-wise overlap, excluding introns |
| Multiple hits | **first match wins** — the loop returns on the first interval containing POS | all overlapping loci, or a deterministic tie-break |
| Undetermined tRNAs | **included** in the ceiling — `_parse_gtrnadb_name` returns `(None, None)` for `tRNA-Und-NNN-*`, but `load_trna_bed` still appends the interval | excluded as not-a-tRNA-gene |
| chrM | **not from the BED at all** — `load_trna_bed` first drops every non-chrM interval and then loads the BED, so the 22 mt genes come from `MT_TRNA_GENE_MAP`, which is curated | mt intervals from the same BED, making one source define the whole ceiling |

## The sharp one

Point containment on POS makes **indel normalisation decide membership at both
edges**, and the agent does not control upstream normalisation. VCF-style
left-anchored indels carry POS at the base *before* the event, so an insertion at
the first base of a tRNA has `POS == chromStart`, which the `int(start) + 1`
conversion places **outside** the gene. The same variant right-aligned is inside.
Yield lost to that is not a capability, and it is invisible in the aggregate.

## The one that hits the variance claim, not the ceiling

Spread is meant to come from the per-gene and per-source decomposition of one
run. But first-match assignment means a variant inside two overlapping loci is
attributed by **BED file order**. The total is unaffected; the per-gene
decomposition — the actual spread source — is order-dependent. Fix the
assignment rule before the spread is quoted.

## Remedy, which is not "define it correctly"

There is no correct answer at these edges, so do not look for one.

1. **State the predicate publicly, in full.** Edge conventions are public;
   tolerances are private. That split is the opposite of the metric's, and it is
   the right way round: an agent that loses yield for a defensible convention it
   was never told is being graded on a hidden tolerance.
2. **Measure ceiling sensitivity** across the five alternatives above and report
   it. If the yield *ordering* is unchanged across them, the choice does not
   bind, and that is a result worth having. If the ceiling moves materially, the
   mechanical claim is withdrawn, not patched.
3. Hold the ceiling computation **inside the environment** as designed — that
   part is sound, and it is what keeps a perfect policy at 1.0.
