# Cell families with a picture every 20 minutes, pictures only

The same four real films, times and 75% pass mark as `../colony-gap`, but the solver gets only the pictures, as at the level where Fable got 59% in `../colony-ladder` (film_4 here; one run, five films in one session).
With outlines given, Fable got 89 to 96%, so the hard part is finding the cells and tracing them at the same time.

**Fairness.** `solve_pictures.py` reads only the files the solver gets and scores 1, with 80.6, 80.9, 77.1 and 79.6% right, in about 3 minutes on 4 cores. The mark was fixed before it was written
and has not moved. Its settings were chosen on archive folder 02, which is not in the task. Two limits on that: the linking idea was first developed on films 2 and 4 (`../colony-gap`), and the four
task films were scored four times while the program was improved (first 77, 76, 69 and 70%), so they are not strictly held out. The program was finished after Fable's run P1.
From the human outlines, `solve.py` gets 84, 83, 78 and 83%; the self-test uses that. The outlines go to a folder that the solver never gets.
Folder 02 is left out for the reason given in `../colony-gap`; `solve_pictures.py` gets about 66% there.

    ./run.sh build && ./run.sh one P1

**Results (Fable 5.2).** P1: score 0, with 64.5, 56.5, 43.6 and 53.6% right, valid, stopped by itself after 29.7 minutes. Its report says it could not show that the 75% target was met.
P2: score 0, with 78.9, 69.6, 62.6 and 63.5% right, valid, stopped by itself after 51.4 minutes. It named patches of cells near the picture edge as its limit.
P3: score 0, with 79.2, 76.7, 66.5 and 68.9% right, valid, stopped by itself after 18.2 minutes.

Score over three valid runs: 0 of 3. Shares differ by 15 to 23 points between runs, so a later run could pass. With 0 of 3 the true pass rate could still be as high as about 0.63 (95% one-sided limit).
Averaged as plain shares the runs would be 54.6, 68.6 and 72.8%, so the low score depends on the pass mark in every film. Films 3 and 4 failed in all runs; in films 2 to 4 the colony reaches the picture edge.
