# Episode 3: condition 1 answered before any environment code

Date: 2026-12-20. Condition 1 of [the pre-build screen](pre-build-screen.md) — *name the
closest published benchmark to this task and its best reported score, and cite it, before
any code* — answered for the candidate shape this repo was heading toward.

**Candidate shape screened:** a long-horizon execution episode on real software and real
data, graded by programmatic checks on the artifact the agent produces, with no LLM judge
and no recorded target number. This is the shape the biologist's pivot memo recommended
(`biologist-notes.md`), the shape the red team's "verify the artifact, not the printed
value" escape produced, and the shape `verifier/` was built for.

## What the search found

| Benchmark | Tasks | Grading | Best reported score |
|---|---|---|---|
| [BixBench3](https://arxiv.org/pdf/2608.25286) (arXiv 2608.25286) | 20 tasks from published studies, 138 graded artifacts, raw data 7–241 GB | **Programmatic.** Four metrics per artifact — row/column recovery F1, numerical agreement (Lin's CCC), categorical-label macro F1, genomic-interval overlap F1 — multiplied into one artifact score; an artifact passes at ≥ 0.80 | **GPT 5.6 Sol 0.48**; Kimi K3 0.47; GLM 5.2 0.46; Claude Opus 4.8 0.46 |
| [OmicsBench](https://arxiv.org/pdf/2610.21074) (arXiv 2610.21074) | 97 tasks, 662 subtasks, 94 tasks private | **Deterministic**, 58 biologically informed graders against an answer key; LLM judges used only in failure-mode analysis | **Opus 5 on OpenCode 0.57 single-pass, 0.67 with gated retries**; Grok 4.3 0.43 / 0.54 |
| [BioAgent Bench](https://arxiv.org/abs/2601.21800) (arXiv 2601.21800) | End-to-end tasks (RNA-seq, variant calling, metagenomics) | **LLM grader** scores pipeline progress and outcome validity | Not obtained; excluded by this repo's no-judge rule either way |

## What it means for the build

**1. The shape is hard, and that is now measured rather than predicted.** Two independent
programmatically graded execution suites put frontier models at 0.48 and 0.57 single-pass.
The project's standing error was predicting difficulty instead of measuring it, always in
the optimistic direction; here the prior art measures it, and it lands below the 0.65 bar.

**2. Our own reporting rule puts the bar in play.** The README requires five attempts,
reported as *k of n*. OmicsBench's gated-retry figure is **0.67 — above 0.65** — on the
same tasks that score 0.57 single-pass. So the published numbers straddle the bar exactly
where our reporting rule sits. An episode in this shape must pre-declare whether the
claim is single-attempt or best-of-k, because the two answers differ across the bar. This
is the sharpest thing the search returned and it was not visible from inside the repo.

**3. The contribution cannot be the hardness mechanism.** PaperBenchX made this objection
for reproduction suites; BixBench3 and OmicsBench make it for execution suites, with
784-, 97- and 20-task scale against our one or two episodes. Programmatic artifact grading
on real pipeline data is published work. Anything built here is a *pilot in a domain*, and
must be described as one.

**4. Two things worth taking rather than inventing.** BixBench3's four artifact metrics
cover the cases `verifier/artifact.py` was reaching for, and they are published and
citable. Its pass threshold is not: **≥ 0.80 is a typed-in literal**, which condition 9 of
our screen forbids ("every tolerance is computed from the quantity's own spread, never
typed in by us"). Borrow the metrics; derive the threshold.

## Status

Condition 1 is **answered and passed** for the shape: no published system clears our bar in
a harness we cannot distinguish from ours, with the retry qualification in point 2.
Conditions 2 to 9 are unanswered, and the next one — denominator — cannot be answered until
the domain and the scored quantity are chosen, which is the person's call.

Nothing has been built for episode 3, by design: this document is the screen's requirement
that condition 1 be answered in writing, with numbers, before the first commit of
environment code.

## Sources

- BixBench3, arXiv 2608.25286: https://arxiv.org/pdf/2608.25286
- OmicsBench, arXiv 2610.21074: https://arxiv.org/pdf/2610.21074
- BioAgent Bench, arXiv 2601.21800: https://arxiv.org/abs/2601.21800
