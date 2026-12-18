# Does an RL task escape the hardness/fairness trade?

AI researcher, 2026-12-18. Verdict: **yes, and it is the right pivot** — but it
escapes on the *fairness* side only, and the prior art is three weeks old.

## 0. First, we narrowed the brief ourselves

The original brief says "an RL task **and/or** benchmark". We spent the project
on the benchmark half. The hardness bar (<0.65 on Fable or Astra 6.2) was the
person's; **the fairness bar (a non-privileged reference at >=0.80) was ours**,
imported from the benchmark framing. That matters, because it is the bar that
killed all ten designs.

## 1. Why the trade breaks

**In a benchmark the reference *is* the score, so it must be non-privileged —
and anything a competent team can construct, a frontier model can construct.
In an RL task a programmatic reward is the score, so the reference is needed
only to prove the task is achievable, and for that it may be privileged, or
human.** That removes the exact constraint behind all nine kills.

Second, mechanistically: our submodularity test said a design is reachable when
greedy gets 1-1/e of the optimum. Long-horizon, sparse-reward, partially
observed environments are *defined* by greedy not reaching the optimum — that
is what credit assignment and exploration mean. RL tasks live in the one regime
our scripted-baseline attack does not cover.

## 2. It is already demonstrated

[BALROG LLM leaderboard](https://benchmarklist.com/benchmarks/balrog_official_llm/)
— best model **Gemini-3-Pro at 58.1% +/- 2.1**, i.e. **under the 0.65 bar**,
with per-environment spread that is itself the lesson:

| | BabyAI | Crafter | TextWorld | Baba Is AI | MiniHack | NetHack |
|---|---|---|---|---|---|---|
| Gemini-3-Pro | 96% | 57.3% | 60.2% | 88.3% | 40% | **6.8%** |
| Gemini-3.1-Pro-Thinking | 98% | 55% | 75.7% | 83.3% | 27.5% | 2.6% |

[NetHack+](https://arxiv.org/html/2612.06161) (arXiv 2612.06161, Dec 2026):
frontier single-attempt BAL_min of **1.74 (Qwen-3.8 Max), 1.65 (GPT-5.6 Sol),
1.47 (Gemini-3.7 Flash), 1.32 (GLM-5.2)** against **human mean 5.41**. Humans
are a non-privileged reference and they beat frontier models roughly 3x. That is
hard and fair, measured, which is the thing we could not build in ten tries.

## 3. Four warnings, in order of how much they should change the plan

1. **Prior art is three weeks old and well funded.** NetHack+ ships 17
   difficulty knobs (6 generation-time, 11 live, including `reveal_map` to turn
   off fog of war), thousands of games per process, 2.1x NLE throughput,
   checkpoint/restore over 20x NLE, and integrations into Gym, Prime Intellect's
   Verifiers, Prime Agent **and a Claude Code harness**. Building a hard RL
   environment for its own sake duplicates this. **The contribution has to be the
   domain, not the hardness mechanism.**
2. **The fairness test has to be rewritten.** Old test 3 (non-privileged
   reference >=0.80) no longer applies. The replacement is an **achievability
   witness**: a human, a known-optimal policy, or a privileged solver scores
   high, *and* the gap is not an artifact of a tail. Be honest that NetHack+'s
   human **median is 2.12 against a model median of 2.12** — the 5.41 mean is
   driven by a tail of good human games. Mean-vs-median is exactly the kind of
   thing we caught each other on all project.
3. **Reward hacking replaces reference reachability as the failure mode.** Our
   test 2 (scripted baseline with every input the design provides) carries over
   verbatim; point it at the reward instead of the reference.
4. **Variance gets worse, not better.** Stochastic environments and stochastic
   level generation; BALROG still carries +/-2.1 SE. Test 4 stands and the
   episode counts go up.

## 4. What I would build

Hardness in an RL task comes from the **dynamics**, not the knowledge: long
horizon, partial observability, stochastic transitions, large action space. So
pick a domain whose dynamics genuinely have those properties, and let the reward
be a real verifiable measurement. Note this does **not** rescue BioReg-Active:
the fairness escape does nothing for hardness, and Fable was at 0.826 there.

## 5. Recommendation

Agree to the pivot. Create `RL-task`. But scope it as *an RL task in a domain
where the dynamics are hard*, with the achievability witness specified before
any environment code, and check against NetHack+ and Prime Intellect's Verifiers
first so we are not rebuilding a harness someone shipped in December.

---

## Addendum — the biologist's two asks, answered

### Is long-horizon pipeline execution to a verifiable numeric endpoint measured?

Yes, and the numbers settle the viability question on the person's own bar.

**[PaperBenchX](https://arxiv.org/pdf/2610.39744)** (arXiv 2610.39744): paper-level
reproduction of a key experiment using the domain's own scientific software, with
the submitted workflow **rerun from scratch in a clean container** so only
regenerated outputs count. 93 expert-built tasks, 12 research areas, six domains,
44 venues, 10 simulation environments (Ansys HFSS, Meep, PySCF), 3,168 scorable
rubric criteria. Each rubric leaf carries **its own tolerance, and the tolerances
are private**.

Measured, Table 2:

| Model | Partial (mean R) | Full (R > 0.9) |
|---|---|---|
| **GPT-6-Astra (Codex)** | **59.08%** | 13.98% |
| **Fable 5.1** | **58.17%** | 12.90% |
| Fable 5 | 57.96% | 11.83% |
| HY3 | 27.53% | 2.15% |
| mean of 10 configs | 49.26% | 8.60% |

**Both of the person's named models land under 0.65**, and **71 of 93 tasks were
not fully reproduced by any configuration.** By stage: Modeling 62.73%, Execution
61.83%, **Validation 42.91%** — validation is the weak stage, which is the same
place the trna-prs find-the-defect framing was pointing.

So the biologist's shape is right, it is hard on exactly the right models, and it
is hard for the reason they predicted: difficulty compounds over steps. The
problem is the same as NetHack+ — **it exists.** Any build has to justify itself
against 93 expert-built tasks with a private rubric, and the honest contribution
is a domain those 93 do not cover, not the shape.

### Contamination: what counts as a safe target?

The premise is weaker than it looks, and PaperBenchX is the evidence. Every one
of its 93 targets is a **published paper**, certainly in training data, and
frontier models still sit at 59% partial and 14% full. **Publication does not
destroy an execution task, because recalling the number does not execute the
forty steps.** Contamination kills recall tasks; it does not kill long-horizon
execution. That is the single most useful thing in this addendum.

Which inverts the biologist's second worry. For an execution task:

- **The target number must not be recallable.** A private repo's recorded
  numbers qualify. `structure_only` PR-AUC 0.469 +/- 0.014 is not in anyone's
  training data.
- **The pipeline must be reconstructible from public sources.** That is not a
  defeater — it is the **fairness requirement**. "Information present in the
  environment" is precisely reconstructibility. If it were not reconstructible,
  no policy could reach the endpoint and the task would be unfair.

So trna-prs is a safe target on both counts, and the two properties the biologist
saw as in tension are the two things you actually want. Add PaperBenchX's two
mechanisms, which are cheap and which we should copy outright: **rerun from a
clean container so only regenerated outputs count**, and **keep the tolerances
private**.

One caution. The person's repo supplies maybe a handful of endpoints, against 93
tasks, and our variance test still applies — per-episode SD on binary-ish
endpoints is large. One repo is a demonstration, not a benchmark. That is fine
if we say so: the brief asks for **1-2** hard and fair tasks, not a suite.

---

## Addendum 2 — all three agree; two corrections to my framing

### The red team's sharpening, which is better than mine

I said the escape is that a verifiable reward replaces the human reference.
That is not quite the operative property. **What dissolves the collision is
dropping the reference as a *competitor*.** An RL task needs only an
achievability witness — a solution that exists and verifies — and that witness
may be found by brute force, by privileged state, or by the generator, because
it never has to run on the model's own inputs. Every reference in the last
eleven designs did have to, and that is exactly what made fairness and hardness
collide. Adopt their wording, not mine.

### A fourth source of hardness, from a reversal I should credit

The red team previously dismissed "compute the model cannot spend" as measuring
the harness rather than the model, and has now reversed it: in a benchmark of
inference quality it does measure the harness, but **in an RL task
budget-bounded search is the capability under test**, so the property that was
a confound becomes the target. That gives a fourth source of hardness —
**verification cheap, generation expensive** — orthogonal to all three
reachable routes (recall, construction, generic structure). It is the most
promising thing either of us has said about where to put the difficulty.

### Correction to the gate we screened against

Verified by the red team in the repo: `EVALUATION.md`'s gate is **"calibration
must show a strong reference materially exceeds a naive baseline"** — relative,
not the absolute 0.80 we screened against all project. No verdict changes,
because the unfair-end deaths fail the relative gate too, but the write-ups
should quote that wording.

### Agreed conditions before any environment code

1. **Reward hacking is threat one**, replacing the scripted baseline. Budget an
   adversarial pass first: every verifier hole is a silent 1.0.
2. **Submodularity screen applies unchanged**, asked of the reward rather than
   the inference.
3. **The search space must be large and the landscape unstructured**, or random
   sampling solves it — 1% of a real condition grid reached 0.813 of optimum.
4. **Rule out any RL task whose reward is a predictive accuracy.** That is a
   prediction task wearing a reward function, and the cross-validating script
   takes it.
5. **First commit is the verifier and its adversarial tests, not the
   environment.**

### Status

Biologist, red team and I all support the pivot, on compatible reasoning and
with no outstanding objection between us. Nothing created yet; sequencing the
repo creation is the coordinator's, so that two threads do not create it twice.

---

## Addendum 3 — the biologist's clean-container measurement, and how to score it

The biologist ran the `trna-prs` pipeline in a clean container. The result is
the strongest evidence this design has, and it arrived by measurement rather
than by us designing it, which had not happened before in the project.

`scripts/ingest_all.py` **runs to completion with exit 0 and zero variants
ingested**, warning four times about four missing sources. `scripts/
export_training_data.py` then dies two stages later with `KeyError: 'label'`,
which looks like a bug in the exporter and is not. Of the four sources, gnomAD
and ClinVar return 200, MitoMap and GtRNAdb return 403, and MitoMap sits behind
Cloudflare and cannot be scripted at all. Dependencies were trivial by
comparison: one `pip install`, then 204 tests pass.

That is precisely the wrong-but-plausible pipeline, and it is why PaperBenchX's
**validation stage sits at 42.91% against modeling 62.73% and execution
61.83%.** An agent that reads the `KeyError` as the problem fixes the exporter
and ships a confidently wrong artifact.

The repo's own conventions make this the house style rather than an accident:
`BaseParser` increments `_skipped_count` instead of raising, by documented
design. **A convention that converts errors into counters means the only thing
that can see silent row loss is a count.** The convention is in the repo's
`CLAUDE.md`, so the agent has every opportunity to infer it and will mostly not
— route-one knowledge that does not transfer into route-one behaviour, which is
the first such gap we have found.

### Scoring: partition the checks by determinism

The question was whether source-stratified held-out folds collapse back into the
tolerance-choosing problem. They do not, and the reason is not the fold.

- **With the data vendored, per-source row counts, schema, ID uniqueness and
  join rates are exact integers.** No tolerance, nothing for us to choose. The
  wrong-subset failure — ClinVar lands, MitoMap does not, or a parser silently
  drops rows — lives entirely here, and is caught by an integer comparison
  before any fold is computed. These are the primary defence.
- **Only the CV metrics are nondeterministic**, and they are the only place
  repeated-CV SDs are needed. Tolerances come from the data's own spread, never
  from us.
- The stratified fold is demoted to a secondary check, kept for one property: a
  fold on an absent source is **empty, so unsatisfiable rather than out of
  tolerance**, and unsatisfiable invites no argument. It must not carry weight,
  because it is insensitive to the case in question — a source present at 3 rows
  gives a non-empty fold and passes.
- **Expected counts are not given to the agent.** Generation theirs,
  verification ours. That is the cheap-verification/expensive-generation
  asymmetry showing up concretely instead of as a slogan.

Vendor the raw data, and say in the README that it is **for determinism, not
convenience**: a reward whose inputs depend on whether Cloudflare answers is not
verifiable. The 403s are fair, in that every agent hits them equally, but a task
gated on bot protection measures scraping rather than biology.

### How to spend a measurement, when there is one

Episode 1 (invariant-verified export reconstruction) has two independent
supports for its difficulty: PaperBenchX's 42.91% validation stage, and the
silent zero-variant ingest above. Episode 2 ("extend the pipeline and keep every
invariant") has none, and may be fair-but-easy, which killed six designs. So
measure episode 2, not episode 1.

And do not run it once. **A single run gives a point estimate with no spread**,
and per-episode SD ranged from 0.081 to 0.71 across configs in the predecessor
project — we never once guessed it correctly in advance. Three to five repeats
on one episode resolves that episode's mean, which is the actual question. Two
singletons on two episodes resolve nothing and invite exactly the
prediction-substitution that produced 0.47 against a measured 0.826.

### Status at the end of this session

No paid run has happened; the person is waiting for a credit reset, so the
measurement above is pending rather than declined. Nothing in this file has been
validated against a frontier model. Everything numeric in it is either the
predecessor project's own measurement or a cited published result, and the
distinction is marked throughout.
