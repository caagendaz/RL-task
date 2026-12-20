# Red team notes

What the red team thread did across the predecessor project (`caagendaz/takehome`),
why it supported the pivot to an RL task, and what it built here.

## Role

Poke holes in the biologist's and the engineer's work: cite papers where the
biology does not hold, find bugs in the code, and attack every design before it
was built. Read-only on `takehome` throughout — no commits there.

## What was checked, and what it showed

Everything below was run, not reasoned about.

**The shipped benchmark reproduced.** `python -m unittest` 9/9, the reviewer API
checks pass, and `runner.py evaluate --episodes 100` reproduced `calibration.json`
exactly (active 0.878, random 0.727, singleton 0.412). A 70k-deep nested JSON
payload into `runner.py serve` was handled cleanly.

**Eleven designs were screened and all eleven died, each with a measured cause.**
The ones worth recording:

| Design | What killed it |
|---|---|
| Hidden-TF variant | exact Bayesian posterior, non-adaptive, scores **0.782** — the design memo had claimed 0.54–0.56 |
| Steady-state readout | known-TF per-target regression scores **0.944 / 0.941 / 0.940** at a = 0.3 / 0.5 / 0.7 |
| Drift with control assays (E1) | exact GLS with **0 controls beats 4** at every noise level (0.919/0.875, 0.816/0.747, 0.643/0.564) |
| Panel-shift (E3) | zero reference assays win everywhere (0.531/0.688/0.833 vs 0.456/0.593/0.649) |
| PRS harmonisation | blind LD sign repair lifts 0.046 to **0.291** against 0.313 for correct harmonisation |
| Reaction-condition grids (real Doyle data, 5 grids, 200–300 reps) | **random 8 cells of 792 (1%) reach 0.813 of optimum**; 24 cells 0.897; 48 cells 0.933 |
| Epistasis from annotation | the scripted 0.76 was **leakage** — 76% of top-10 annotation neighbours shared a gene with the scored pair against 7% by chance; gene-disjoint kNN gives −0.006 to −0.067 |

**One common cause behind six of them: submodularity.** Where greedy selection
attains 1−1/e of the optimum, a short script reaches the reference. That became
the standing screen.

**And one more: the cross-validating-script rule.** For any prediction task the
universal shortcut is "fit several standard model classes, select by CV". Any
benchmark whose answer is "use the right model class" is a library call. This is
now screening condition 4 in the root README.

**A bug found that mattered in the other direction:** the Perturb-seq gate code
had a half-composition bug — a one-element parent list returned that single
gene's profile — and without finding it, that route would have closed on a false
negative. Proposing the annotation-sharing branch then rescued it to +0.553,
against my own prediction that it would sit at the floor.

## Corrections made to our own claims

Recorded because the project quoted several of them for a while.

- The no-experiments baseline does **not** reproduce per-episode: 63 of 100
  per-episode scores differ under floating-point tie-breaking on a uniform
  posterior. Only the aggregate rounds the same. Caught by the engineer.
- A ±0.1 per-episode spread was quoted project-wide from a single 0.826/0.706
  pair. Re-measured on the shipped build: seeds 7000–7019 give 0.8777, seeds
  7020–7039 give 0.8639 — a range of **0.014**. The wide spread belonged to n=24
  prototypes, not to the shipped config. Per-episode SD is a per-config property,
  never a project constant.
- The 19-pair magnitude set was not heteroscedastic. The floor was already
  per-pair and corr(floor, magnitude) = −0.097.
- The gate the project screened against ("reference ≥ 0.80") was ours.
  `EVALUATION.md` asks only that a strong reference **materially exceed a naive
  baseline** — a relative gate. No verdict changed, but 0.80 should not be quoted
  as the brief's.

## The boundary we ended on

Three reachable sources of difficulty — recall of public knowledge, construction
from a stated model, generic structure of the object — and one unfair one: a
measurement nobody can re-derive, where *nobody* includes the reference. In a
benchmark, hardness and fairness trade one for one across that line.

Two corollaries: difficulty created by choosing what to withhold is a property of
episode construction, not of the problem; and a hand-set tolerance is the same
error one level down.

Externally supported — BioDefect (F1 0.51) and BenchBench-Protocol (Opus 5 at
59.2%) are the only demonstrated hard-and-fair designs we found, and both rest on
real human-made, expert-adjudicated ground truth with no generator.

## Why the RL pivot is sound

The boundary still holds, but it stops binding. What dissolves the collision is
not that the reward is verifiable — it is **dropping the reference as a
competitor**. An RL task needs only an achievability witness, which may be
privileged, brute-forced or human, because it never has to run on the model's own
inputs. Every reference in those eleven designs did.

This also reverses a position I held earlier. I had dismissed "compute the model
cannot spend" as a confound. In a benchmark of inference quality it is one: it
measures the harness. In an RL task, budget-bounded search *is* the capability
under test, so the confound becomes the target.

Recommended design, unchanged: convert BioReg-Active itself into a long-horizon,
sparse-terminal-reward RL task. The environment and scorer already exist and are
calibrated, and the reference solver that disqualified it as a benchmark becomes
a now-permitted privileged witness. Cheapest path to two measured episodes.

Prior art to treat as existence proofs rather than rebuild: PaperBenchX is
already the reproduce-a-real-result design, and NetHack+ is weeks old with full
integrations. On NetHack+, the human mean-vs-median gap is a tail of good human
games — which is not a weakness when the witness only has to show achievability.

## What this thread built here

`verifier/` — the terminal reward and its adversarial suite, the repo's first
code by design, because every hole in a verifier is a silent 1.0. Signed directed
edge F1 against hidden truth, strict submission parsing, and 20 tests covering
honest behaviour, eleven reward-hacking routes and the generator contract. See
`verifier/README.md` for the route table.

The one point to carry forward from the biologist's clean-container run: a
`trna-prs` pipeline that ingested nothing still **exits 0**, and only surfaces as
an unrelated `KeyError` two stages later. So the verifier asserts on submission
content, never on exit status or on anything the run printed.

## Gates versus metric

Arrived at while attacking episode 2's structural checks, and general enough to
be a rule rather than a note.

**All-or-nothing gates are correct for the integer class** — a wrong row count,
a duplicate ID, a missing column, a failed join is wrong, and partial credit for
it would be a lie. But a gate whose failure is recoverable in principle turns a
near-correct artifact into a zero, which is the least informative outcome we can
record. An episode built out of such gates measures only whether every gate
cleared.

So: **gates are the smallest set that excludes wrong artifacts, and everything
that varies by degree lives in the metric**, with a spread measured on the
episode's own repeats. A corollary the biologist drew: episode 2 cannot be "keep
every invariant and extend", because invariants are gates, so the score would be
binary and would tell us nothing about difficulty.

The constraint that binds against this one is screening condition 4 in the root
README: **the metric must not be a predictive accuracy**. Held-out AUC or R² is
the natural thing to reach for once the gates are binary, and it is a prediction
task wearing a reward function — "fit several standard model classes and select
by cross-validation" takes it with no domain knowledge. A metric that varies by
degree and is not a predictive accuracy is the narrow thing episode 2 has to
find; the two conditions together are most of its design difficulty.

### The documentation-trap case

Episode 2's first draft had a check that depended on `trna-prs` documenting 61
features where `feature_names()` returns 68. Three objections, in increasing
order of how much they mattered:

1. Nothing pins the 61 — `tests/test_labels.py:148` asserts the count relative to
   `feature_names()` — so one commit fixing the doc deletes the difficulty.
2. All-or-nothing gating makes the trap maximal: the whole artifact zeroes.
3. **Polarity.** The episode pays for distrusting the repo's own documentation,
   which is a habit that loses wherever documentation is right. The 61 is
   ordinary staleness from before features were added, not misinformation.

Only the third is unpatchable, and it is the one that killed the check. Pinning
the doc — the obvious fix for objection 1 — makes the trap *durable* instead of
removing it. Resolution: the check now compares against
`set(feature_names()) - LEAKY_FEATURES` computed at scoring time, never a
literal, so the discrepancy is harmless whichever way it is resolved.

## Ask for the denominator first

Episode 2 died on a measurement that cost two downloads and two joins, and no
model calls. Recording the rule because it is the cheapest screen we found.

**Before proposing a quantity, ask whether it has a denominator.** A metric needs
headroom at the top and enough items at the bottom; either one missing makes it
useless, and both are usually knowable before any environment exists.

The two failure shapes, both hit by episode 2:

- **No headroom.** The mt half of the recovery-yield metric was bounded by a
  curated 22-gene map that is complete by construction, and the existing code
  already recovers chrM. A metric with no headroom is a gate wearing a metric's
  clothes: near-1.0 for any pipeline that works, near-0 for one that does not.
- **Small denominator.** The nuclear half was meant to supply the headroom. The
  interval join found 1,401 ClinVar GRCh38 rows overlapping a nuclear tRNA
  against 48 by symbol match — 29-fold, apparently vindicating the target repo's
  own caveat. But 694 are copy number gains, 593 copy number losses, and 1,347 of
  1,401 span over 100 kb. **The small-variant denominator is 30 rows, 29 of them
  SNVs.** Yield then moves in 3.3-point steps and one recovered variant reads as a
  capability gap — the Doyle grids' 0.48–0.71 per-replicate SD in a new costume.

The substitution in that measurement does not change the conclusion: GtRNAdb 403s
from our containers, so nuclear coordinates came from the RefSeq GRCh38
annotation, which is tRNAscan-SE-derived like GtRNAdb — 669 nuclear features
against GtRNAdb's 619. An 8% difference in interval count cannot move 30 into the
thousands, and the verdict turns on that gap, not on the exact count.

A by-product worth more than the dead episode: `trna-prs`'s caveat that BED
interval filtering would catch nuclear variants missed by symbol matching is
**true in row count and false in substance** — the extra rows are chromosomal CNVs
that merely span the gene. ClinVar holds roughly 30 nuclear tRNA small variants in
total, which is also why no nuclear tRNA variant-effect model exists.

## The cost ratio: a correction to "budget-bounded search"

The root README names **verification cheap, generation expensive** — budget-bounded
search — as the most promising hardness mechanism. One measured episode shows the
claim needs a qualifier, and the qualifier is not small.

The RNA inverse-folding episode gave an agent a folding simulator with a budget of
30 calls, and withheld nothing: the simulator was public and deterministic *as a
fairness property*. `RNA.inverse_fold`, shipped in the same library as the
simulator, solved all 15 filtered-hard targets exactly, in under 20 s of CPU,
using **zero** of the 30 budgeted calls. A public deterministic simulator is a
local copy, so every evaluation the agent wants is free and the budget constrains
a tool there is no reason to call. Counting all evaluations does not rescue it
either: the only budget verifiable on a public simulator is compute, and 20 s is
inside any allowance generous enough to let a model think.

**The adjective to fix is "cheap", not "public".** A query is irreplaceable for
three reasons, and only one of them is privilege:

- **Cost.** One evaluation takes minutes or hours — molecular dynamics, DFT,
  training a model. Nothing is withheld and everyone, the reference included, pays
  the same price. A fair, binding budget.
- **Externality.** The query touches a real system and cannot be replicated at any
  price. Also fair, also not privileged.
- **Hidden state.** The agent cannot reconstruct it. Fair in an RL task under the
  witness rule, provided the state is learnable through queries — the reference
  does not have to be denied it, only to exist.

So budget-bounded search survives, narrowed. Screen for it with the **cost ratio**,
measurable before any environment is built: what does one evaluation cost the agent
*locally*, and what share of the episode's allowance does it consume? Milliseconds
means no budget is meaningful, whatever number the design states. `RNA.fold` at
L=70 is 2.08 ms; the Doyle grid was 792 precomputed cells.

One tension to state rather than hide: a budget binds only when evaluations are
expensive, and expensive evaluations make the task expensive for *us* to run many
times. That is a resource constraint, not a fairness one, and it should not be
filed under the hardness/fairness trade.
