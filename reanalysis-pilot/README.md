# Reanalysis pilot: reproduce a published analysis from its raw deposit

Four pilot tasks. Each gives the agent the raw data deposit of a paper published between July and
December 2026, the paper's methods text, and a notes file, and asks for the numbers the paper
reports. Only the final numbers are graded. 86 graded numbers in total.

| Task | Paper | Deposit | Questions | What the work is |
|---|---|---|---|---|
| `t1_respirometry` | Mouret et al., J Insect Sci 26(4):ieag076, doi:10.1093/jisesa/ieag076 (CC BY-NC) | doi:10.5281/zenodo.21295638 (CC BY 4.0) | 18 | 28 raw instrument exports to oxygen slopes, control correction, gas-law rates, allometry, Arrhenius fit, thermal performance curve |
| `t2_gulls` | Van Malderen et al., Ecol Evol 16(9):e74269, doi:10.1002/ece3.74269 (CC BY) | doi:10.5281/zenodo.19677789 (CC BY 4.0) | 30 | 12 field tables with inconsistent IDs joined into one per-egg table, nest density from coordinates, five mixed models |
| `t3_tribolium` | Gruntz and Grainger, Biol Lett 22(10):20260444, doi:10.1098/rsbl.2026.0444 (CC BY) | doi:10.5281/zenodo.21705081 (CC BY 4.0) | 16 | per-population growth models, meta-regression, rate ANOVAs, zero-inflated count models |
| `t4_salmon` | Morin et al., Conserv Physiol 14(1):coag097, doi:10.1093/conphys/coag097 (CC BY) | doi:10.5281/zenodo.23213643 (CC BY 4.0) | 22 | one tidy table: group comparisons and simple models (a shallow control) |

Paper text was taken from the PMC open-access copies. Data files are unchanged from the deposits.
The authors' code and outputs are not given to the agent.

## What the agent sees

`tasks/<task>/task/`: `TASK.md` (instructions), `paper_methods.md` (methods text, results
withheld), `notes.md` (facts from the authors' code that the paper does not state and the data
cannot reveal, such as which traces were excluded by eye), `data/`, `questions.json`.
The agent writes `answers.json`.

## Grading

`grade.py <answers.json> tasks/<task>` compares each answer with `key.json`. An answer passes if
it is within one unit of the last digit the paper reports (`spec.json`); counts and degrees of
freedom must be exact. The task score is the fraction passed. The grader returns `scored`,
`generator_error` or `evaluator_error`; only the first carries a score.

## Fairness evidence

- `ref/` holds a reference solution per task that reads only the agent-visible folder. Run in
  `key` mode it scores 18/18, 30/30, 16/16 and 22/22, and every key value rounds to the number
  printed in the paper. The reference solutions were written independently of the authors' code
  (Python where the authors used R) and consult it only for choices the paper leaves open; those
  choices are what `notes.md` records.
- Questions whose published value could not be reproduced from the deposit, or that depend on an
  undocumented quirk, were left out (for example the optimum temperature in task 1 and the
  month-0 fecundity test in task 3).

## Cheap scripted baseline

The same solutions in `naive` mode follow the paper text only: no `notes.md`, no data clean-up.

| Task | Reference | Paper-text-only script |
|---|---|---|
| t1_respirometry | 1.00 | 0.50 |
| t2_gulls | 1.00 | 0.70 |
| t3_tribolium | 1.00 | 0.75 |
| t4_salmon | 1.00 | 0.86 |
| Mean | 1.00 | 0.70 |

## Running a model

`harness/run.sh` (same design as the fault-recovery harness): the unmodified Claude Code CLI in a
container with R and Python, no network except the model API, signed-in plan credential only.
`./run.sh build`, `./run.sh selftest`, `./run.sh smoke`, `./run.sh all`. Results go to
`harness/runs/`.

## Rebuilding

`build/build_tasks.py <deposits_dir> <papers_dir> tasks` regenerates the agent-visible folders
from local copies of the deposits and the extracted paper text. `key.json` is the output of the
reference solution in `key` mode.
