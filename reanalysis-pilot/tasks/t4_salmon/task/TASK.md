# Reproduce the numbers of a published analysis

You are given the raw data deposit of a published study and the methods text of its paper.
The paper's results are withheld. Reproduce the quantities listed in `questions.json`.

Files here:
- `paper_methods.md`: the methods sections of the paper as plain text. Some values that are
  themselves questions are replaced by `[masked]`. Equations and tables lose their layout in
  plain text; `notes.md` restates the equations that matter.
- `notes.md`: facts from the authors' analysis records that are not in the paper and cannot be
  derived from the data files. Where the notes and the paper differ, follow the notes.
- `data/`: the data files of the authors' public deposit, unchanged, with their README or codebook
  where one exists. The authors' code and outputs are not included.
- `questions.json`: the quantities to report. Each has an `id`, a `question` and a `unit`.

Write `answers.json` in this directory: one JSON object mapping every question id to a number.
Report full precision, not rounded values. Leave out an id only if you cannot compute it.

Scoring: an answer counts if it is within one unit of the last digit the paper reports for that
quantity (counts and degrees of freedom must be exact). Your score is the fraction of questions
answered correctly. You have one attempt, no checker and no network access.
R 4.4 (tidyverse, lme4, lmerTest, car, emmeans, glmmTMB, metafor, minpack.lm, readxl) and
Python 3 (numpy, pandas, scipy, statsmodels, openpyxl) are installed.
