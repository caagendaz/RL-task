# Cell families in two films

Trace 28 cells back through two real microscope films of unstained HeLa cells and date every division. Score 1 needs all 28 right:
the ancestor, and the birth frame within one frame (`grade.py`, `key.json`).

**Source:** the DIC-C2DH-HeLa training films of the Cell Tracking Challenge (images by G. van Cappellen, Erasmus MC), from
[Zenodo 15608194](https://zenodo.org/records/15608194), CC BY 4.0.

**Why it could be hard:** unstained cells have weak edges and touch, so simple segmentation breaks. One lost cell or swapped pair of
neighbours fails the task.

**Fairness.** The key comes from the published human tracks. All 15 divisions were also checked by eye, and each one is clear to within a frame.
Four links that the tracks leave open because of a gap were set by eye (`BY_EYE` in `build.py`). End cells whose origin is unclear at the
image edge are left out. Assigning each end cell to the nearest start cell gets 21 of 28 ancestors.

    ./run.sh build && ./run.sh one H1

**Results (Fable 5.2):** 1 and 1, all 28 cells right both times, by looking at enlarged frames. Too easy for the 0.65 target.
