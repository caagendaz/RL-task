# Cell families with a picture every 20 minutes

The fair version of the level at which Fable broke in `../colony-ladder` (59% right at 20 minutes between pictures, one run). Real films and human-corrected tracks from Zenodo 7260137,
unaltered. Only the number of pictures is reduced. The human-checked outline of every cell is given, under numbers drawn anew for each picture, so the task is about who became whom and
not about finding cells. The pass mark is 75% in each of four films, fixed before any Fable run.

**Fairness.** `solve.py` uses only the shipped files. It gets 84, 83, 78 and 83%. It was developed on films 2 and 4; films 1 and 3 were tested once, afterwards. Taking the nearest cell after rescaling gets 7 to 22%.
A fifth colony in the archive (folder 02) is left out because the same method gets 61% there, so it could not be shown to be solvable at this mark. That choice was made after seeing the method's
result, and before any Fable run on this task. The margin is thinnest in film 3 (788 right, 760 needed).

**Unknown.** Giving the outlines makes this easier than the ladder level, so Fable's 59% does not carry over.

    ./run.sh build && ./run.sh one G1

**Result (Fable 5.2, one valid run G1, 69.7 minutes).** Score 1: 95.2, 96.4, 89.3 and 95.5% right, above the reference method in every film. Fair, but too easy for the 0.65 target.
A second run was stopped early because the first was not close, and is not a score.
