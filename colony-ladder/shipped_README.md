# Cell families in five growing colonies: analysis task

You are working in `/workspace` on a Linux machine with no network access and @MEM@ GB of memory. A process that goes over
the memory limit is killed. `python3` is installed with numpy, pandas, scipy, scikit-learn, scikit-image, OpenCV, matplotlib and Pillow. You can open PNG images to look at them. Nobody
is available to answer questions.

Five phase-contrast films (100x) show colonies of the bacterium *Corynebacterium glutamicum* growing in a single layer. Cells look dark. They grow, divide about
once every 65 minutes and push each other outwards. A dividing cell can snap into two, and its halves can swing to a new position. Work out which cell at the
start each listed cell at the end descends from.

Each film covers 200 minutes of a different colony. They differ in how often a picture was kept: every 2 minutes in `film_1`, 5 in `film_2`, 10 in `film_3`, 20 in
`film_4` and 40 in `film_5`. The films get harder in that order, and the last ones may not be fully solvable. Each film is scored on its own by the share of cells that are right.

## Data, in `/workspace/data/film_1/` to `/workspace/data/film_5/`

- `minute_000.png` to `minute_200.png`: the frames, 966 by 1104 pixels, 8-bit grey. The number is the minute of the film.
- `start_cells.csv`: the cells in the first frame, each with a point inside the cell (`x` to the right and `y` down, in pixels from
  the top left).
- `end_cells.csv`: the cells to trace in the last frame, in the same format.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: an object with `film_1` to `film_5`. Each holds one entry for every cell in that film's `end_cells.csv`, giving the
   start cell it is or descends from, for example `{"film_1": {"E1": "S57", "E2": "S3"}, "film_2": {"E1": "S12"}}`. Give your best answer for every cell; a wrong answer costs no more than a missing one.
2. `report.md`: up to a page on how you traced the cells, how you checked the result, and the share of cells you expect to be right in each film.
