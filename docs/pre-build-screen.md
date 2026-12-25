# The pre-build screen

Every future episode design clears this before any environment code is written.
Nine conditions, cheapest first. Seven are carried from the predecessor project
(`caagendaz/takehome`) and from this repo's own notes; two — **prior art** and the
**cost ratio** — are new, and are the two the RNA inverse-folding episode of
2026-12-19 would have been stopped by.

Run order matters more than it looks. Conditions 1 to 3 cost one web search and a
back-of-envelope measurement, and each one has now closed a design on its own. The
expensive conditions are 5 to 8, and nothing should reach them until the first three
have passed.

A condition does not have to be passed. It has to be **answered in writing, with a
number**, before the first commit of environment code. "Not applicable, because the
episode states no budget" is a pass for condition 3; "we think it is expensive" is
not.

---

## 1. Prior art *(new)*

**Name the closest published benchmark to this task and its best reported score, and
cite it, before any code.**

The search must cover the task as the agent will see it, not the domain. Report:
the paper, the harness condition closest to ours, the best score in that condition,
and the best score of any configuration including tool-using and tool-free ones.

**Why it is first.** The RNA inverse-folding episode was built in full — environment,
reference, five tests, a fresh hard set, and a bootstrap — before anyone searched.
arXiv 2612.13014 (*Auto-Evolved Kits for Nucleic Acid Design*, submitted
2026-12-09) reports **90 of 100 on Eterna100-V1 in an LLM-only, no-tools, no-shell
harness** that returns the fold and the base-pair distance, which is our harness
down to the returned fields, against our 0.65 bar — and **100 of 100 from standalone
programs with no model calls at all**. One search would have closed it. It cost an
evening instead.

The condition also has a recorded save: stereoselectivity closed on published
numbers before any chemistry scoping was done — a public corpus supports a reference
at AUPRC ~0.93 and the same source reports a plain random forest at ~0.83 — which is
the cheapest close in the project.

**Fails if** a published system scores above our hardness bar in a harness we cannot
distinguish from ours, or a tool-free program saturates the canonical benchmark for
the task.

## 2. Denominator *(carried: `red-team-notes.md`, "Ask for the denominator first")*

**Before proposing a quantity, state its headroom and its item count.**

A metric needs room at the top and enough items at the bottom, and both are usually
knowable from public data with no environment in existence. The two failure shapes:

- **No headroom.** Episode 2's mitochondrial half was bounded by a curated 22-gene
  map that is complete by construction, and the existing code already recovers
  chrM. A metric with no headroom is a gate wearing a metric's clothes.
- **Small denominator.** Episode 2's nuclear half: 1,401 ClinVar GRCh38 rows overlap
  a nuclear tRNA, but 1,347 of them span over 100 kb, and the **small-variant
  denominator is 30 rows**. Yield then moves in 3.3-point steps and one recovered
  variant reads as a capability gap.

Cost to answer for episode 2: two downloads and two joins, no model calls.

**Fails if** headroom is bounded by construction, or the item count is small enough
that one item moves the score by more than the per-episode SD.

## 3. Cost ratio *(new)*

**What does one evaluation of the environment cost the agent on its own machine, and
what share of the episode's stated allowance does it consume?**

Measure it. Report seconds per call and calls-per-allowance, not an adjective.

Milliseconds means no stated budget is meaningful, whatever number the design
writes down. `RNA.fold` at L=70 is **2.08 ms**; the Doyle reaction grid was **792
precomputed cells**; `RNA.inverse_fold`, one import away from the simulator the
verifier uses, solved **55 of 57** filtered-hard targets in 92 seconds of CPU using
**zero** of the 30 budgeted calls. Both budget-based designs failed this and neither
was checked.

**The qualifier that matters, and it is not small.** This condition does not rule
budget-bounded search out. A query is irreplaceable for three reasons, and only one
of them is privilege:

- **Cost.** One evaluation takes minutes or hours — molecular dynamics, DFT,
  training a model. Nothing is withheld and everyone, the reference included, pays
  the same price. **A fair, binding budget.**
- **Externality.** The query touches a real physical system and cannot be replicated
  at any price. Fair, and not privileged.
- **Hidden state** the agent cannot reconstruct. Fair in an RL task under the
  achievability-witness rule, provided the state is learnable through queries — the
  reference does not have to be denied it, only to exist.

So the adjective to fix is **cheap**, not **public**. The earlier generalisation —
"a budget must bound something the agent cannot replicate locally, and anything of
that kind is the privileged oracle the screen forbids" — is **wrong and should not be
quoted**; it ruled out the cost and externality cases by mistake. A public
deterministic *and cheap* function is the only case the inverse-folding episode
proves anything about.

One tension to state rather than hide: a budget binds only when evaluations are
expensive, and expensive evaluations make the task expensive for *us* to run many
times. That is a resource constraint, not a fairness one, and it does not belong
under the hardness/fairness trade.

**Fails if** the episode states a call budget and one call costs the agent
milliseconds, or the whole allowance is reachable inside any CPU allowance generous
enough to let a model think.

## 4. Artifact *(carried: `project-conclusion.md` §"The reusable method", test 1)*

**Name the public artifact that supplies the domain knowledge without supplying the
answer, and check that a policy given only that artifact scores at the floor.**

If you cannot name the artifact, the design is in the trap where the identifiers
*are* the signal: anonymise and the task dissolves, leave the names in and recall is
uncontrollable. If a policy given only the artifact scores well, the artifact is the
answer key — MitoTIP alone is **ROC-AUC 0.97 zero-shot** on variant pathogenicity
and is a downloadable file.

**Fails if** no artifact can be named, or the artifact-only policy is not at the
floor.

## 5. Scripted baseline, with every input *and* the degenerate policy *(carried, and strengthened by the walk below)*

**Run a no-domain-knowledge script with every input the design gives the agent:** the
scored episode's inputs, any shared artifact, **other episodes' answers, and any item
sharing a component with the scored item.** The last clause exists because a leaking
neighbour looks exactly like a knowledge-based neighbour: 76% of the top-10
annotation neighbours in the Perturb-seq design shared a gene with the scored pair
against 7% by chance.

**The list must include the degenerate policy — doing none of the thing under test.**
This clause is new here, and it comes from the walk below: two designs died because
zero controls beat four at every drift level, and zero reference wells won
everywhere. Neither was caught by a baseline, because the baseline lists did not
contain "allocate nothing". If the scored decision is *whether and how much* to do
something, the baseline that does none of it is a required entry.

The standing baseline is greedy coverage plus a mean-centred linear map, plus, for
any prediction-shaped reward, *fit several standard model classes and select by
cross-validation*, which carries no domain knowledge and attains the maximum over
whatever list it is given.

**Fails if** any such script reaches the hardness bar. Measured examples: a 75-line
script at **0.766**, a ten-line annotation-borrowing script at **0.76 of the
ceiling**, a textbook three-line heuristic solving **83–88% on the first call**.

## 6. Submodularity *(carried, unchanged, asked of the reward rather than the inference)*

**Does the value of a set exceed the sum of its parts, and does the complementarity
transfer across items?**

If returns diminish, greedy selection is provably within 1 − 1/e of the optimum and
near-optimal sets are abundant, so a short script reaches the reference. Six designs
were not beaten by six clever shortcuts; they were beaten by one theorem. On five
real Doyle HTE grids, **8 random cells of 792 (1%) reach 0.813 of the optimum**; 24
cells reach 0.897.

If complementarity *is* present, check immediately whether it transfers across
items, because where it does not, the reference cannot reach it either — which is
how the project's best candidate closed.

**Fails if** the measurement-choice step is submodular maximisation under a
cardinality constraint.

## 7. Reference, against the relative gate *(carried, with the project's own correction)*

**A reference must materially exceed a naive baseline**, quoted as a **maximum over
methods a competent entrant would try**, measured on **fresh** episodes the
implementation was not tuned on, with the gap's interval away from zero.

Two corrections to how this project used to state it:

- The old bar, "a non-privileged reference scores ≥ 0.80", **was ours, not the
  brief's**. `EVALUATION.md` in `takehome` asks only for a material margin over a
  naive baseline — a relative gate. No verdict changed when we found this, but 0.80
  should not be quoted as if the project set it.
- In an RL task the reference is **not** a competitor. The requirement is an
  **achievability witness** — a solution that exists and verifies — which may come
  from brute force, privileged state or the generator, because it never has to run
  on the model's own inputs. Report the witness as a **distribution, not a mean**.

**Fails if** the best method a competent entrant would try does not clear a naive
baseline by more than the per-episode SD. Measured failures: best fair policy at
**0.08 of the achievable range** at budget 16 and **0.12** at budget 24; a
biologist-specified reference at **0.13 of the replicability ceiling**.

## 8. Variance, per config *(carried)*

**Measure per-episode SD for this config. Never carry it as a project constant.**

Measured spread across configs in the predecessor project: **0.081** on the shipped
build, **0.014** across two 20-seed batches of it, and **0.48 to 0.71** on anything
scored as best-cell-found — a factor of six. A power table that assumed 0.24 is
wrong by two to three times at the wide end, where 100 to 150 episodes are needed to
resolve a mean to ±0.1. Cluster the bootstrap where items share structure, and treat
a deterministic reference's spread as a floor rather than as a stand-in for a
model's.

**Fails if** the SD is quoted from another config, or the episode count cannot
resolve the gap condition 7 needs.

## 9. Reward shape *(carried: `red-team-notes.md`, "Gates versus metric")*

Three constraints on the reward, which bind against each other and are most of any
episode's design difficulty:

- **Gates are the smallest set that excludes wrong artifacts; everything that varies
  by degree lives in the metric.** All-or-nothing gates are correct for the integer
  class — a wrong row count, a duplicate ID, a missing column, a failed join is
  wrong, and partial credit for it would be a lie. But a gate whose failure is
  recoverable in principle turns a near-correct artifact into a zero, the least
  informative outcome we can record.
- **No reward that is a predictive accuracy.** Held-out AUC or R² is the natural
  thing to reach for once the gates are binary, and it is a prediction task wearing
  a reward function.
- **Every tolerance is computed from the quantity's own spread, never typed in by
  us.** A hand-set tolerance is the redaction error one level down. So is
  difficulty created by choosing what to withhold: if the measured difficulty moves
  when you change which documents an episode ships with, the difficulty is yours,
  not the problem's.

And the polarity check, from the documentation-trap case: an episode must not pay
the agent for a habit that loses wherever the world is in order. Distrusting the
repository's own documentation is such a habit.

**Fails if** the score is effectively binary across gates, or the metric is a
held-out predictive accuracy, or any tolerance is a literal.

---

## Validation: the twelve closed designs, walked

Each of the project's closed designs has a measured cause of death. The test below
is whether the screen *as written above* would have reached that cause before any
environment code — and, where it would not, saying so.

Numbering follows the thread summaries (`final/red-team-summary.md` §2,
`proposal/what-we-learned.md`, `final/sim-decides-episode.md`); the summaries
themselves differ by one or two on borderline screens, so counts elsewhere in the
project may read eleven or thirteen.

| # | Design | Measured cause | First condition that reaches it | Caught pre-build? |
|---|---|---|---|---|
| 1 | Original BioReg-Active (any gene regulates) | non-adaptive design plus textbook enumeration already scores 0.72–0.76 | 5 | **Yes** |
| 2 | TF-hub redesign (built, ~$8) | exact joint posterior over C(24,5) scores **0.782** non-adaptive; Fable 0.826 / 0.926 against a predicted 0.47 | 5 | **In principle only** — see below |
| 3 | Steady-state readout (built, ~$8) | known-TF per-target regression on x = u + a·y reaches **0.944 / 0.941 / 0.940**; Fable 1.000 | 5 | **Yes** |
| 4 | Hidden response mechanism | a solver that ignores the mechanism still scores **0.87** | 5 | **Yes** |
| 5 | Latent-drift controls (E1) | exact GLS with **0 controls beats 4** at every drift level (0.919/0.875, 0.816/0.747, 0.643/0.564) | 5, only via the degenerate-policy clause | **No, as the screen stood** |
| 6 | Shared-shift panel (E3) | zero reference wells win everywhere (0.531/0.688/0.833 vs 0.456/0.593/0.649) | 5, same clause | **No, as the screen stood** |
| 7 | Method choice | a default analysis came within **0.05** of the best choice on real GTEx data | 5 | **Yes** |
| 8 | PRS harmonisation | blind LD sign repair lifts 0.046 to **0.291** against 0.313 for correct harmonisation, with no allele columns | 5 | **Yes** |
| 9 | Perturb-seq find-the-best screen | best fair policy reaches **0.08** of the achievable range at budget 16, **0.12** at 24 | 7 | **Yes** |
| 10 | Norman non-additive pairs | a ten-line annotation-borrowing script reaches **0.76 of the ceiling** (leaking a shared gene 76% of the time vs 7% by chance); the fair reference then reaches **0.13** of the replicability ceiling | 5 then 7 | **Yes** |
| 11 | Reaction-condition grids (5 real Doyle grids) | **8 random cells of 792 (1%) reach 0.813 of optimum**; per-replicate SD **0.48–0.71** | 6, then 8, then 3 | **Yes** |
| 12 | Stereoselectivity / biocatalysis | public corpus supports a reference at AUPRC ~0.93; the same source reports a plain random forest at **~0.83**, and the gap is the training set | 1 | **Yes — it is how this one actually closed** |
| 13 | trna-prs (pathogenicity, person-level, find-the-defect) | **MitoTIP alone, zero-shot, ROC-AUC 0.97 / PR-AUC 0.88** from a downloadable file; person-level dies to the cross-validating script; find-the-defect closes on recall of a public convention | 4, then 5, then 9 | **Yes** |
| 14 | RNA inverse folding | published **90/100 in our exact harness**, **100/100 tool-free**; `RNA.inverse_fold` **55/57** at zero budget cost; hard set was 56/57 isolated-pair targets, empty under `noLP` | 1, then 3 | **Yes** |
| — | tRNA episode 2 (this repo) | mt half complete by construction; nuclear small-variant denominator **30 rows** (re-measured against real GtRNAdb intervals on 2026-12-21: **31**, 5 labelled, 0 pathogenic; see `episode2-screen.md`) | 2 | **Yes** |

### What the screen does not catch

**Designs 5 and 6, the control-allocation family.** Both died because the decision
under test has no value: where most measured quantities have no active cause, those
measurements already form a control, so dedicated controls are wasted budget. No
condition asked *whether the scored decision is worth anything*, and both baseline
lists omitted the policy that does none of it. The walk is the reason condition 5
now carries the degenerate-policy clause explicitly. Credit where it is due: the
screen as it stood before tonight would have missed two of fourteen, and the people
who wrote it said so at the time — "never compare a fixed strategy to an oracle" is
in `what-we-learned.md`, it just never became a clause.

**Design 2, in the way that matters most.** The baseline *was* run and the design
*was* built anyway, because the baseline was a weak implementation of itself: the
memo predicted 0.54–0.56 for a policy that in fact reaches 0.782. Condition 5 would
have been recorded as passed. The screen's weak point is not coverage, it is
implementation quality, and the only defence in it is condition 7's "maximum over
methods a competent entrant would try, measured on fresh episodes" — a procedural
requirement, not a test. Two of the project's own recorded errors are exactly this
(a reference under-measured at 0.63 that a 75-line script took to 0.766; a repair
policy whose flat 0.04 curve meant the implementation stalled, recorded as *not
measured* rather than as a negative). **A condition that is passed by a bad
implementation of the attack is not passed.**

**Nothing here predicts a model's score.** Four designs died to a frontier model
sitting at or above the reference (0.826, 0.926, 1.000), and the screen reaches
those only where a script also gets there — which, for designs 2, 3 and 4, it did.
Where no script gets there, the screen is silent about the model, and the project's
record on predicting that is an error of about 0.4 in one direction. Measure; do not
predict.

**Cost ratio is silent, not passing, for most episodes.** Episode 1 of this repo
passes condition 3 only incidentally: one evaluation is a full pipeline run against
vendored data, minutes of CPU, but the episode states no call budget at all, so the
condition does no work for it either way. Worth saying rather than claiming a pass
it does not need.

### The shape all of it shares

Twenty seconds of CPU, greedy at 1 − 1/e, a three-line heuristic, a downloadable
scores file, a published tool-free solver at 100 of 100. Each one is the same
finding: **something cheap already gets there.** Conditions 1, 3, 4, 5 and 6 are
five ways of asking that question, and they are cheap in the same way the answers
are.
