# Cell families with a picture every 20 minutes, pictures only

The same four real films, times and 75% pass mark as `../colony-gap`, but the solver gets only the pictures, as at the level where Fable got 59% in `../colony-ladder` (film_4 here; one run, five films in one session).
With outlines given, Fable got 89 to 96% (one run), so without them it loses 16 to 46 points.

**Fairness.** `solve_pictures.py` reads only the files the solver gets and scores 1, with 80.6, 81.2, 77.2 and 79.8% right, in about 4 minutes on 4 cores. So the task can be solved, shown by a program
that was tuned with sight of its scores: the mark was fixed before the program was written, and its settings were chosen on archive folder 02, but the linking idea was first developed on films 2 and 4, and
the task films were scored four times while the program was improved (first 77, 76, 69 and 70%, a fail). It was finished after Fable's run P1. On folder 02 it gets about 65%, and that colony is left out.

**Review after P1 to P3.** Three agents checked the key, looked for shortcuts and judged fairness.
- Key: all 240 links on which dense optical flow and the tracks disagreed were listed, and the 176 that lead to listed cells were viewed. 12 of 3,895 answers were wrong, from 3 swapped pairs of daughters. `SWAPS` in `build.py` corrects them. No score changes.
- Shortcuts: the best cheap method (optical flow) gets 22 to 38%. Names, order and image files hold no trace of the key.
- Sturdiness: 13 of 15 moderate changes to the program's settings still pass. One setting alone, without the vote of five, passed 27 of 75 times. Film 4 fell to 64% in the worst variant.
- Edge: no listed cell lacks a visible ancestor in any picture. Cells at least 100 pixels from the edge are 81 to 83% right, so the edge costs points but does not decide the pass.
- Fixed since: the text now says that cells can leave the picture, which cells are not listed, and that one film under 75% fails the whole result. The grader refuses links and pipes and keeps the key away from
  the solver's files. A run that reaches the stated time limit now counts.

    ./run.sh build && ./run.sh one Q1

**Results (Fable 5.2), first version of the text and key (commit aa2b3b5).** P1: score 0, with 64.5, 56.5, 43.6 and 53.6% right, valid, stopped by itself after 29.7 minutes. Its report says it could not show that the 75% target was met.
P2: score 0, with 78.9, 69.6, 62.6 and 63.5% right, valid, stopped by itself after 51.4 minutes. It named patches of cells near the picture edge as its limit.
P3: score 0, with 79.2, 76.7, 66.5 and 68.9% right, valid, stopped by itself after 18.2 minutes.

Score over three valid runs: 0 of 3. Shares differ by 15 to 23 points between runs, so a later run could pass. With 0 of 3 the true pass rate could still be as high as about 0.63 (95% one-sided limit).
Averaged as plain shares the runs would be 54.6, 68.6 and 72.8%, which also misses 75% in each run. Films 3 and 4 failed in all runs; in films 2 to 4 the colony reaches the picture edge.

**Results, corrected version (commit 8206d3f).** The text changed, so these runs are counted apart from P1 to P3. Score: **0 of 5** (95% one-sided upper limit on the pass rate about 0.45).

| run | film_1 | film_2 | film_3 | film_4 | mean of films | score | minutes | tool calls |
|---|---|---|---|---|---|---|---|---|
| Q1 | 83.4 | 81.0 | 70.4 | 77.7 | 78.1 | 0 | 44.6 | 88 |
| Q2 | 92.7 | 90.6 | 73.0 | 85.5 | 85.4 | 0 | 27.2 | 40 |
| Q3 | 69.1 | 64.0 | 55.5 | 69.0 | 64.4 | 0 | 45.3 | 46 |
| Q4b | 82.4 | 79.3 | 73.4 | 68.4 | 75.9 | 0 | 133.5 | 177 |
| Q5 | 55.2 | 48.2 | 45.2 | 45.1 | 48.4 | 0 | 18.9 | 45 |
| mean | 76.6 | 72.6 | 63.5 | 69.1 | 70.5 | | | |

Q4, the first try at the fourth run, was cut off by the plan's usage limit after 12 minutes and is not a score. All five runs stopped by themselves, and none names an outside source.

What the 0 rests on: film_3 failed in every run, and Q1 and Q2 failed on film_3 alone. If the mean over the films had to reach 75% instead, Q1, Q2 and Q4b would pass, a score of 0.6.
So the all-films rule, which was fixed before the first run, matters to the result. The reference program itself clears film_3 by about 22 cells.

**Where the wrong cells are (Q1, Q2, Q3, Q4b, Q5).**
- A hard core: 15, 24, 132 and 69 cells of films 1 to 4 are wrong in all five runs, against 0.3, 0.7, 5 and 1.6 expected if errors were independent. Only 13 of them got the same wrong ancestor each time, so they do not point to a wrong key.
- Edge: end cells within 60 pixels of the picture edge are wrong about twice as often (54% against 29%), but they are 4% of the cells, and 92% of the errors lie further in.
- film_3 has 40 such cells, most on the left side where the colony leaves the picture. Each run got 31 to 36 of them wrong, and `solve_pictures.py` gets 27 wrong, so they lower film_3 for any method.
  Without them Q2 would just pass (75.0%) and the score would be 0.2; the program would get 79.0% on film_3.
- Method: the three runs that solved all links of a step together (Q1, Q2, Q4b) passed 2 or 3 films each. The two that let each cell pick its parent alone (Q3, Q5) passed none.
- Time did not help: the best run took 27 minutes, the longest 134. Fable's own estimate was too high in four of five runs, by up to about 40 points in Q5.
- No run tried to reach the network, the key, the outlines or the source dataset.

**Effort level.** `run.sh` passes no effort level, so all eight runs (P1 to P3, Q1 to Q5) used the default of Claude Code, which its documentation gives as `medium` for Fable 5.2 (not read from the transcripts; CLI pinned at 2.1.353).
Higher levels were not tested and could score better, so the 0 of 5 holds for `medium` only.

**X1 (`xhigh`)** was cut off by the usage limit after 72 minutes and is not a score. Its unfinished answer had 71.2, 69.6, 62.3 and 66.0% right.
From M1 on, `run.sh` freezes the box at a usage limit and continues the same session after the reset. Paused time does not count toward the three hours, and `pauses.txt` lists the pauses.

**Results at `max` effort (Fable 5.2, same task files).** M1: score 0, with 88.8, 81.0, 78.1 and 74.3% right (695 of 936 in film_4, 7 cells short), 135 minutes of work, paused once by hand and resumed.
M2: **score 1**, with 90.9, 90.6, 79.9 and 85.7% right, 157.5 minutes, no pause, better than `solve_pictures.py` in every film. Its tool calls show no network use and no look at the key or outlines. M3 was stopped on request and is not a score.
So Fable fails at the default effort (0 of 5) and can pass at `max` (1 of 2). This version should not be called hard without naming the effort level.

What M2 did: ten rounds of rebuilding in 157 minutes; candidate links from several motion estimates per step, also shifted by 12 pixels in eight directions, chosen together by an integer programme; checks against biology (division timing, area, smooth motion) in place of answers; a vote of ten variants, weighted by doubtful links.

Share right by kind of cell (medium = mean of Q1 to Q5):

| cells | number | medium | M1 | M2 | solve_pictures.py |
|---|---|---|---|---|---|
| all | 3,895 | 70 | 80 | 87 | 80 |
| largest move in a step under 30 px | 920 | 83 | 90 | 96 | 91 |
| largest move in a step over 70 px | 192 | 22 | 54 | 38 | 46 |
| end cell within 60 px of the edge | 173 | 46 | 65 | 64 | 57 |
| family lost 3 or more members out of view | 65 | 28 | 48 | 51 | 60 |
| path over 300 px | 438 | 53 | 66 | 78 | 59 |

Number of divisions, cell length and crowding make little difference. Large moves are hard for every solver, so longer gaps would fail the reference program first. `../colony-crop` tests the one property where the program is ahead of M2.

**More runs at `max` effort, same files as M1 and M2.** M4: **score 1**, with 93.6, 94.2, 81.7 and 90.6% right, 129 minutes. M5: **score 1**, with 94.5, 94.7, 90.4 and 93.8% right, 115 minutes.
Both valid, no pause, no try at the network, key or source dataset. M5 once listed the processes in its box and saw the runner's command line (model, effort, time limit). M6 was paused on request after 6 minutes and is not a score.
**So Fable passes 3 of 4 at `max` effort, and this version is not hard at that level.** M1 is the only run that failed.

Why the scores rose from M1 to M5: nothing carried over. Every run had a new box with an empty home folder and output folder, the same 52 data files, and the same start record (model, CLI 2.1.353, tools). The image was rebuilt between M3 and G1;
M3's and M6's boxes hold the same installed files by name and size. Four scores rise in order by chance 1 time in 24. The runs differ mainly in how they estimated motion (our reading, not tested by experiment):

| | M1 | M2 | M4 | M5 |
|---|---|---|---|---|
| right overall (%) | 80.4 | 86.7 | 90.0 | 93.3 |
| largest step over 70 px (%) | 54 | 38 | 56 | 68 |
| motion | one smooth field, three starts | optical flow and shifted copies | four registrations compete by linking cost | seeds where two estimates agree, spread cell by cell |

What is left: M5 has 260 wrong cells. 133 are also wrong in M4 (26 expected by chance), 88 of them with the same wrong start cell. 54 are wrong in all four runs, 33 of them in film_3. They move far and sit near the edge.
