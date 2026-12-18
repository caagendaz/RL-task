# Biologist notes

What this thread contributed to the RL pivot: the viability argument, the measured
state of the candidate environment, and the episode design that follows from it.
Written by the biologist thread; the red team's and the researcher's own notes are
beside this one.

## 1. Why the pivot is viable

The gate that killed four of the eleven predecessor designs was "a non-privileged
reference policy must score at least 0.80". That bar was invented inside the
project, not required by the brief, which asks only for *hard and fair*. For an RL
task, fairness needs four things: the reward is verifiable and not hackable, the
information needed is present in the environment, the optimum is reachable, and the
score is not dominated by noise. A human reference out-scoring the model is not
among them — that requirement belongs to a benchmark, where a reference is how
solvability is proved.

So the hard-but-unfair quadrant partly reopens. Only partly: of the four deaths
there, all four stay dead, because their unfairness was noise, not an artificial
ceiling. Pair interactions genuinely do not transfer across genes (0.13 of the
replicability ceiling) and the Norman screen's functional signal is genuinely too
weak to localise (0.12). Noise-dominated fails RL fairness too.

**What does not change: a specified generative model gets inverted.** That was
finding 1 of the predecessor project and it is a property of the task, not of the
scoring rule. A simulated RL environment built from a model we state fails exactly
as the eleven benchmarks did. In particular, *do not build a wet-lab simulator.*

## 2. What the reviews changed
Added after the red team and the AI researcher replied to the assessment above. Three things changed my design, and one measurement changed the build order.

### 1. The methods-section dilemma (red team), accepted with their escape
Their attack: if the endpoint is a number a working scientist obtained, the procedure is in that scientist's write-up. Supply the methods and the task is instruction-following plus plumbing; withhold them and the difficulty is set by what we chose to withhold — the same redaction error that killed the injected-defect family. No middle exists.

I accept this and adopt their escape: **make the endpoint a verifiable property of the artifact rather than a recorded value.** The agent's output must pass consistency checks, round-trip, and reproduce within the data's own spread on a held-out fold. Nobody published a recipe for that, so there is nothing to redact, and the reward stays programmatic.

This supersedes my own framing of "reach a specified number such as PR-AUC 0.469". That number can still be a *secondary* check, but it cannot be the primary target, because a target number is precisely what a methods section hands over.

### 2. Tolerance must be derived, not set (red team)
My "hand-set tolerance" was the redaction error one level down: a number we choose that silently fixes the difficulty. Tolerances must come from the quantity's own replicate or split-half spread. This repo supplies them — the repeated-CV SDs are recorded — so the rule is: **every tolerance is computed from the data, and none is typed in by us.** Pair this with the researcher's point below and the tolerance is also private.

### 3. Contamination is a weaker threat than I claimed (researcher), and it inverts
The researcher found **PaperBenchX** (93 expert-built paper-reproduction tasks, clean-container rerun, private per-criterion tolerances): GPT-6-Astra 59.08% partial / 13.98% full, Fable 5.1 58.17% / 12.90%, and 71 of 93 tasks fully reproduced by no configuration. All 93 targets are *published*, hence certainly in training data, and models still sit near 59% partial. **Recalling a number does not execute forty steps.** Validation is their weakest stage at 42.91%, which is where my find-the-defect framing had pointed.

That inverts my second worry. The requirement is not that the pipeline be unreconstructible — reconstructibility *is* the fairness condition "information present in the environment", and without it no policy could reach the endpoint. The requirement is only that the **endpoint not be recallable**, which a private repo's numbers satisfy. The two properties I thought were in tension are the two we want.

It also means the shape exists already, so our contribution has to be the domain, not the shape, and one repo is a demonstration rather than a suite. That is fine against a brief asking for 1–2 tasks. Two mechanisms to copy outright: **clean-container rerun** and **private tolerances**.

### 4. The environment-versus-analysis check (red team's fifth threat), measured
They asked for the fraction of failures that are environment rather than science, before committing. I ran the pipeline in a clean container. What broke, in order:

| Stage | Outcome | Cause |
|---|---|---|
| `python -m src.pipeline` (demo) | passed | — |
| `python -m pytest` | 3 collection errors, then **204 passed / 15 skipped** | environment: missing `scipy`, `scikit-learn`; one `pip install` fixed all of it |
| `scripts/ingest_all.py` | **exit 0, 0 variants ingested** | data absent: all four raw sources missing, each one a WARNING |
| `scripts/export_training_data.py` | `KeyError: 'label'` | downstream of the empty ingest, not an analysis error |
| source reachability | gnomAD 200, ClinVar 200, **MitoMap 403, GtRNAdb 403** | network policy; MitoMap additionally sits behind Cloudflare and the repo's own docs say to fetch it in a browser |

Three conclusions, and the third is the most useful thing I found today:

- **Dependency failures are real but trivial** — one install command, four packages, no judgement. The red team's worry that SWE-bench already measures this does not bite here, because this failure mode is one step deep.
- **Data acquisition is the real environment hazard**, not dependencies. Half the sources are unreachable from a sandboxed container and one cannot be scripted at all. So the raw data must be **vendored into the container image**; an agent made to fetch it is being scored on network luck. This is exactly what PaperBenchX's clean-container rerun does.
- **The pipeline exits 0 having ingested nothing.** A wrong-but-plausible run completes silently and only crashes two stages later with an unrelated-looking `KeyError`. That is the failure mode worth building the task around, and it is also a verifier requirement: **the reward must assert on the artifact's content and row counts, never on exit status or a printed number.** It independently reproduces the red team's reward-hacking point from the other direction.

### 5. Measure before predicting
Taken: two cheap episodes, measured on Fable, before any further build. Our record on predicted difficulty is 0.47 predicted against 0.826 and 0.926 measured.

### Revised recommendation (end of section 2)
Pivot, as before. Build it as a **clean-container, vendored-data pipeline environment** whose endpoints are **verifiable artifact properties** with **tolerances derived from the data's own spread and kept private**, on the private trna-prs repository. Order: the red team's verifier and adversarial tests first, then my episode design, then two measured episodes.

## 3. Episode design
Biologist thread, written while the Fable-measurement spend question is with the person and before the red team's verifier lands. Everything here is provisional against that verifier.

### Fixed constraints inherited from the reviews
1. **Endpoint is a verifiable property of the artifact**, never a recorded value (red team's methods-section dilemma). The recorded numbers can only be secondary checks.
2. **Tolerances are computed from the data's own spread**, never typed in by us. The repo supplies them: repeated-CV SDs run 0.014 to 0.035 PR-AUC across feature sets.
3. **Raw data is vendored into the container image for determinism**, stated as such in the README. Measured: MitoMap and GtRNAdb are both 403 from a sandbox and MitoMap sits behind bot protection, so a task that fetches them scores scraping.
4. **Clean-container rerun**, copied from PaperBenchX, so only regenerated outputs count.
5. **The verifier asserts on artifact content and row counts, never on exit status or a printed number.** Measured reason: `ingest_all.py` exits 0 having ingested zero variants.

### Episode 1 — reconstruct the export, verified by invariants
**Given:** the repository with `data/raw/` vendored, dependencies uninstalled, and `data/db/` and `data/export/` empty.
**Required:** produce `data/export/trna_training.csv` and its meta JSON.
**Verified, all programmatic and none of them a published number:**
- the structure table's 1,508 rows each have `base` matching `chrM.fa` at `genomic_position`, complemented on the 8 minus-strand genes (I reproduced this independently: 1,508/1,508, zero mismatches);
- flagged `is_anticodon` bases spell the correct anticodon in 22/22 genes;
- per-source row counts are internally consistent with the store's own indices;
- the export round-trips: re-deriving features from the stored variants reproduces the CSV;
- a held-out fold reproduces within the quantity's own repeated-CV spread.

**Why the last bullet is stratified by source, and what actually carries the weight.** A partially-ingested run — ClinVar lands, MitoMap does not, or a parser silently drops rows via `_skipped_count` — yields plausible row counts *and* a plausible PR-AUC. I first proposed the stratified fold as the defense. The researcher corrected the framing, and the correction resolves the tolerance worry rather than restating it: **partition the checks by whether the quantity is deterministic.**

- With the data vendored, per-source row counts, schema, ID uniqueness and join rates are *exact integers*, not distributions. They carry **no tolerance at all**, so there is nothing for us to choose, and the wrong-subset failure lives entirely in this class. An integer comparison catches it before any fold is computed. **These are the primary defense.**
- Only the downstream CV metrics are nondeterministic, and they are the only place the repeated-CV SDs are needed. Tolerance-choosing was never a problem outside this class.
- The stratified fold stays as a *secondary* check, for one property the integers lack: a fold on an absent source is empty, hence **unsatisfiable rather than out of tolerance** — and unsatisfiable invites no argument. But it cannot carry the weight, because a source present at 3 rows gives a non-empty fold and passes.

**Corollary, following PaperBenchX on private tolerances:** the expected counts are not given to the agent. It therefore cannot self-check, which is the point — verification is ours, generation is theirs. That is the cheap-verification/expensive-generation asymmetry stated concretely.

**Why it is hard.** Not the dependencies — one `pip install`, then 204 tests pass. The difficulty is that failure is silent: zero-variant ingest exits 0, and the first visible symptom is `KeyError: 'label'` two stages downstream in the exporter, which is not where the fault is. PaperBenchX's stage breakdown agrees: validation 42.91% against modeling 62.73% and execution 61.83%.

### Episode 2 — candidate, with its own objection
The obvious second episode is find-the-defect, and that family died once already because an injected defect is rule-shaped and the difficulty becomes whatever we chose to withhold. The live candidate instead: **extend the pipeline** (add a source or a feature group) and verify that every invariant above still holds *and* that the leave-one-gene-out fold does not collapse. This has no redaction because nothing is hidden; the agent's own change is the thing under test.

**Objection I cannot yet answer:** "extend it and keep the invariants" may be fair but easy, which is six of our eleven deaths. It needs measurement before it needs design.

### Build order
Red team's verifier and adversarial tests, then this, then two measured episodes. No predictions substituted for measurements: ours were 0.47 against 0.826 and 0.926.

### How to spend a single approved measurement
Settled with the researcher. **Repeats on one episode, not one run each on two.**

- Episode 1's difficulty has two independent supports — PaperBenchX's validation stage at 42.91%, and the silent zero-variant ingest I measured here. Episode 2's has none. So the measurement goes to episode 2.
- A single run gives a point estimate with no spread. Per-episode SD ranged 0.081 to 0.71 across configs in the previous project and we have never once guessed it in advance, so a lone 0.58 would decide nothing and we would argue about it instead. **Three to five repeats on episode 2** resolves that episode's mean well enough to answer the only live question, which is whether it is fair-but-easy.
- Cost is similar either way: same harness, same episode, and the repeats are the cheaper half because nothing is rebuilt between them.

### One sentence for the episode 1 spec, verbatim
The repo's conventions require parsers to increment `_skipped_count` rather than raise on bad rows, so **silent row loss is the house style and only an exact count can see it.** The convention is documented in the repo's own `CLAUDE.md`, so the agent has every opportunity to infer it and will mostly not act on it — route-one knowledge that does not become route-one behaviour, which is the first such gap this project has found.

## 4. One principle, derived twice from opposite ends

Settled with the red team after the verifier landed. **The harness must never report
success for an absence.** These are one failure mode, not four:

- an empty truth set scoring a free 1.0 (generator side);
- zero rows ingested with exit status 0 (environment side, measured above);
- a missing or malformed submission scored as a number rather than rejected;
- an exit code with nothing behind it.

All four get an error, never a score. The verifier already does this on the
generator side — `ValueError` on empty truth or duplicate gene names rather than a
reward — and episode 1's scorer must do it on the artifact side, by asserting on
exact row counts rather than on completion.

It is worth recording that this arrived from two directions independently: from
attacking the reward, and from running the candidate pipeline and watching it
succeed at nothing.

## 5. A claim of mine, narrowed

I argued that a withheld-generator variant of BioReg-Active "collides with
submodularity again". That is overstated, and the red team's correction is right:
our submodularity result was measured with the generator **known**, so greedy had a
correct objective to be greedy over and the 1−1/e guarantee was over something the
selector could evaluate. Withhold the generator and the agent must learn the
objective while selecting against it, so the guarantee does not transfer
automatically. It may still hold empirically — a wrong-but-reasonable surrogate
getting most of the way is exactly what killed the drift and panel-shift designs —
but that is unmeasured and should not be asserted either way.
