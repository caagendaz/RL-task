# Cell families with a picture every 20 minutes, pictures only

The same four real films, times and 75% pass mark as `../colony-gap`, but the solver gets only the pictures, as at the level where Fable got 59% in `../colony-ladder` (film_4 here; one run, five films in one session).
With outlines given, Fable got 89 to 96% (one run), so without them it loses 10 to 45 points.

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

**Results, corrected version:** none yet. The text changed, so these runs are counted apart from P1 to P3.
