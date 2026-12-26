# Cell families in two growing colonies

Trace every bacterium in the last frame of two real films back to the first frame, about 230 minutes earlier: 942 and 935 cells, 123 start cells in
each. Score 1 needs at least 97% right in both films (`grade.py`); the task text states that aim. No errors are planted.

**Source:** films 02 (frames 405 to 640) and 01 (430 to 660) of "Tracking one-in-a-million" ([Zenodo 7260137](https://zenodo.org/records/7260137),
CC BY 4.0), *Corynebacterium glutamicum* with manually corrected tracks. The key is those tracks.

**What changed from `../colony-film`.** There, only cells on which the human tracks and a tracker agreed were scored. Looking at the largest
disagreements showed that the human tracks were right, so that rule had removed the hard cells. Here all cells count, except those within 30 pixels
of the image edge.

**Why it could be hard.** A dividing cell can snap apart so that one half lands where a neighbour was. A tracker that follows overlap then gives the half to the
wrong family, and all its descendants are wrong too.

**Fairness.** `solve.py` reads only the shipped files. It was developed on film 1, where it gets 97.3%. Film 2 was held out: the 97% bar was
already written into `grade.py` when the solver first ran on it, and it got 97.9%. The margin on film 1 is thin (917 right, 914 needed). At least one division in film 1 looks
wrong in the human tracks, so a perfect score is not expected.

    ./run.sh build && ./run.sh one P1

**Results (Fable 5.2):** one valid run, score 1, with 99.6% (938 of 942) and 99.5% (930 of 935). Fable beat the reference tracker on both films, so the task is
fair but far too easy for the 0.65 target. Two earlier runs were cut off (usage limit, Docker stopped) and do not count, and a second run was stopped early.
