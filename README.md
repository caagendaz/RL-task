# RL-task

## Status (2026-12-20)

- **Built:** the terminal reward verifier for the signed-directed-edge task and its
  adversarial suite (`verifier/`, 34 tests, all passing), plus an artifact checker
  for file-deliverable episodes.
- **Not built:** any live episode. Episode 2 (recovery yield on the `trna-prs`
  pipeline) was withdrawn after its denominator measured at about 30 small variants
  (`docs/episode2-design-v2.md`). The RNA inverse-folding episode closed on prior art.
- **Not measured:** no episode in this repo has been run against a frontier model.
- **Open:** PR 1 adds `docs/pre-build-screen.md`, which this README already links
  below; the link resolves once PR 1 is merged.

One or two **hard and fair** RL tasks. Hard means a score below 0.65 on Fable 5.2
or GPT-6.2 Astra. This repo exists because eleven benchmark designs in the
predecessor project (`caagendaz/takehome`) failed to clear both bars at once, and
an RL framing removes the specific reason they failed.

## Why an RL task and not another benchmark

**In a benchmark the reference *is* the score, so it has to be non-privileged —
and anything a competent team can construct, a frontier model can construct too.**
Every design we killed died on one of three reachable routes: recall (the
knowledge is textbook), construction (the reference is buildable), or generic
structure (a standard procedure attains it without domain knowledge).

**An RL task drops the reference as a competitor.** It needs only an
*achievability witness* — a solution that exists and verifies — and that witness
may be found by brute force, by privileged state, or by the generator, because it
never has to run on the model's own inputs. Every reference in those eleven
designs did have to. That is the whole escape, and it is narrower than "the
reward is verifiable".

Mechanically it also lands in the one regime our attacks never covered. Our kill
mechanism was submodularity: if greedy selection gets 1−1/e of the optimum, a
script reaches the reference. Long-horizon, sparse-reward, partially observed
environments are *defined* by greedy not getting there.

## Correction to the gate we screened against

For most of the predecessor project we screened designs against an absolute bar
of "a non-privileged reference scores ≥ 0.80". **That bar was ours, not the
brief's.** `EVALUATION.md` in `takehome` asks only that calibration show **a
strong reference materially exceeds a naive baseline** — a *relative* gate. No
verdict changed when we found this, because the unfair-end deaths fail the
relative gate too, but nothing here should quote 0.80 as if the project set it.

## Where the hardness comes from

Not from hard knowledge — that is route one. From the dynamics:

- long horizon, so difficulty compounds across steps;
- partial observability and stochastic transitions;
- a large action space;
- and the one we think is most promising, **verification cheap, generation
  expensive**: budget-bounded search. In a benchmark of inference quality,
  "compute the model cannot spend" is a confound that measures the harness. In an
  RL task, budget-bounded search *is* the capability under test, so the confound
  becomes the target. It is orthogonal to all three reachable routes.

> **Correction (2026-12-20): the budget bullet needs a qualifier it did not have.**
> The RNA inverse-folding episode tested it and closed: `RNA.inverse_fold`, one
> import from the simulator, solved 55 of 57 hard targets using none of the 30
> budgeted calls, and a published LLM-only harness identical to ours scores 90 of
> 100 (arXiv 2612.13014). What that proves is narrow: **a budget on queries to a
> cheap public deterministic function is unenforceable**, because the agent solves
> offline and submits once. A budget is fair and enforceable where one evaluation
> is genuinely **expensive** (molecular dynamics, DFT, training a model), where the
> query touches a **real physical system**, or where it depends on **hidden state**
> learnable through queries. The adjective that kills it is *cheap*, not *public*.
> A version written the same night, that any enforceable budget needs a privileged
> oracle, was wrong and should not be quoted. The measurable form is condition 3,
> cost ratio, of [the pre-build screen](docs/pre-build-screen.md) (PR 1); details
> in `docs/red-team-notes.md`.

## Evidence the bar is clearable

| Source | Result |
|---|---|
| [BALROG LLM leaderboard](https://benchmarklist.com/benchmarks/balrog_official_llm/) | best model 58.1% ± 2.1 overall; NetHack 6.8%, BabyAI 96% |
| [PaperBenchX](https://arxiv.org/pdf/2610.39744) (arXiv 2610.39744) | **GPT-6-Astra 59.08% partial / 13.98% full; Fable 5.1 58.17% / 12.90%**; 71 of 93 tasks never fully reproduced by any configuration |
| [NetHack+](https://arxiv.org/html/2612.06161) (arXiv 2612.06161) | frontier 1.32–1.74 BAL_min vs human mean 5.41 |
| [BioDefect](https://arxiv.org/pdf/2605.20788) (arXiv 2605.20788) | real pre-fix bioinformatics defects: best F1 0.51, larger LLMs not beating smaller |

Two honest caveats about that table. NetHack+'s human **median** is 2.12 against a
model median of 2.12 — the 3× gap is a tail of good human games, so the
achievability witness is doing less work than the mean suggests. And
PaperBenchX's existence is the main argument *against* building another
reproduction suite: the contribution has to be the domain, not the hardness
mechanism.

**Added 2026-12-20: a published hard design with no expert key.**
[BenchBench-Cloning](https://arxiv.org/abs/2610.33355) (arXiv 2610.33355) executes
a submitted protocol in a cloning simulator and passes it only on an exact match to
a hidden target sequence. 50 of its 65 tasks have no expert key and no rubric, and
the best model scores **27.0%** on a single attempt. That is this repo's
architecture (hidden expected artifact, programmatic check of its content) in
published form, and it corrects the predecessor project's claim that expert
adjudication was the only demonstrated route to a hard benchmark. The paper does
not answer whether a competent reference could derive its targets, so it is
precedent for the mechanism, not a validation of fairness. Its simulator *checks*
an artifact against public mechanics rather than *generating* the answer, which is
the distinction that keeps it clear of the designs the predecessor project killed.

## Grading and reporting

From the comparison in `takehome`'s `final/benchbench-comparison.md` (cited throughout, but not copied into either repo; the conclusions it supports are restated in `takehome`'s `project-progress/ai-researcher/project-conclusion.md`, *Corrections, 2026-12-20*):

- **No LLM judge in the reward.** Both BenchBench papers grade with a judge that is
  itself one of the evaluated models (GPT-5.6 Terra in Protocol, GPT-6 Astra on
  Cloning's construct-design tasks), and FlowBench and BixBench do the same. An RL
  reward is optimised against, so a judge's errors become a gradient, and its
  failure modes cannot be listed for the adversarial tests the build order
  requires.
- **Attempts, reported as k of n.** Single-attempt and best-of-10 differ by
  **27% to 72%** (Cloning) and **59.2% to 75.3%** (Protocol). Near-binary scoring
  at three attempts can only return 0, 1/3, 2/3 or 1, so **five attempts is the
  floor**, and results are stated as "k of n attempts passed", not bootstrapped.
- **Pilot, not benchmark.** The benchmarks compared have 784, 149, 65, 53 and 35
  tasks. This repo has one or two episodes.

## Contamination

Weaker than it looks. Every one of PaperBenchX's 93 targets is a published paper,
certainly in training data, and frontier models still sit at 59% partial / 14%
full. **Contamination kills recall tasks, not execution tasks** — recalling a
number does not execute forty steps. So for an execution task:

- the **target number** must not be recallable (a private repo's recorded results
  qualify);
- the **pipeline** must be reconstructible from public sources — that is not a
  leak, it is the fairness requirement. "Information present in the environment"
  *means* reconstructible.

Two mechanisms worth copying outright from PaperBenchX: rerun the submitted
workflow **from scratch in a clean container**, so only regenerated outputs
count, and keep **tolerances private**.

## Build order

**The first commit is the verifier and its adversarial tests, not the
environment.** Every hole in a verifier is a silent 1.0, so reward hacking is
threat one and replaces the scripted baseline as the thing to budget for.

Screening conditions, carried over and adapted:

1. **Reward hacking pass** — adversarial attempt on the verifier before any
   environment code.
2. **Submodularity screen**, unchanged, asked of the reward rather than the
   inference.
3. **Search space large, landscape unstructured** — otherwise random sampling
   solves it. In a real condition grid, 1% of the cells reached 0.813 of optimum.
4. **No reward that is a predictive accuracy.** That is a prediction task wearing
   a reward function, and "fit several standard model classes and select by
   cross-validation" takes it with no domain knowledge.
5. **Achievability witness specified before the environment**, and reported as a
   distribution, not a mean.
6. **Per-episode SD measured per config**, never carried as a project constant.

## Provenance

Designed jointly by three threads — biologist, red team and AI researcher — with
the predecessor project's full post-mortem in
`caagendaz/takehome` and the thread write-ups under `final/`.
