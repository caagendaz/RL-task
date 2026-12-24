# Cell families with a picture every 20 minutes, pictures only

The same four real films, times and 75% pass mark as `../colony-gap`, but the solver gets only the pictures, as at the level where Fable got 59% in `../colony-ladder` (film_4 here; one run, five films in one session).
With outlines given, Fable got 89 to 96%, so the hard part is finding the cells and tracing them at the same time.

**Fairness.** People could outline the cells: the published outlines were corrected by hand. From those outlines `solve.py` gets 84, 83, 78 and 83%, so outlines plus a known method pass.
No program here does both steps from the pictures alone. The people who corrected the outlines had a picture every minute, so some outlines may rest on more than the solver sees.
The pass mark was fixed before any Fable run on this task. The outlines go to a folder that the solver never gets. Folder 02 of the archive is left out for the reason given in `../colony-gap`.

    ./run.sh build && ./run.sh one P1

Results: none yet.
