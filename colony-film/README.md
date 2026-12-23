# Cell families in a growing colony

Trace 700 bacteria in the last frame of a real film back to the 121 cells of the first frame, 200 minutes earlier. Score 1 needs at least 98%
right (`grade.py`); the task text states that aim.

**Source:** film 02, frames 400 to 600, of "Tracking one-in-a-million" ([Zenodo 7260137](https://zenodo.org/records/7260137), CC BY 4.0),
*Corynebacterium glutamicum* with manually corrected tracks.

**Why it could be hard.** There are too many cells to follow by eye. The cells touch, push each other several pixels a minute, and snap apart when
they divide. A small error rate per frame adds up over 200 frames. Simple overlap linking gets 93%.

**Fairness.** `solve.py` uses only the shipped files. It agrees with the human tracks on 700 of the 742 cells in the last frame, and only those 700 are listed
and scored, so every scored answer has two independent witnesses. The other 42 were left out: some lie against the chamber wall, and in at
least one case the published tracks look wrong (two cells exchanged at the division in frame 150). By construction the solver scores 100% on this
key, so that figure is not a measure of its accuracy. The scored cells may also be a little easier than average.

**Results (Fable 5.2):** 1 and 1, with 692 and 696 of 700 right. Too easy for the 0.65 target. `../colony-pair` is the harder version.

    ./run.sh build && ./run.sh one B1
