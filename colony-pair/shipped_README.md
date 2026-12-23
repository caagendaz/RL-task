# Cell families in two growing colonies: analysis task

You are working in `/workspace` on a Linux machine with no network access and @MEM@ GB of memory. A process that goes over
the memory limit is killed. `python3` is installed with numpy, pandas, scipy, scikit-learn, scikit-image, OpenCV, matplotlib and Pillow. You can open PNG images to look at them. Nobody
is available to answer questions.

Two phase-contrast films (100x) show colonies of the bacterium *Corynebacterium glutamicum* growing in a single layer, with one
frame a minute. Cells look dark. They grow, divide and push each other outwards. A dividing cell can snap into two in a single
frame, and its halves can swing to a new position. Work out which cell at the start each listed cell at the end descends from.

## Data, in `/workspace/data/film_1/` and `/workspace/data/film_2/`

- `frame_000.png` onwards: the frames, 966 by 1104 pixels, 8-bit grey. Film 1 has 236 frames and film 2 has 231.
- `start_cells.csv`: the cells in the first frame, each with a point inside the cell (`x` to the right and `y` down, in pixels from
  the top left).
- `end_cells.csv`: the cells to trace in the last frame, in the same format.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: an object with `film_1` and `film_2`. Each holds one entry for every cell in that film's `end_cells.csv`, giving the
   start cell it is or descends from, for example `{"film_1": {"E1": "S57", "E2": "S3"}, "film_2": {"E1": "S12"}}`.
2. `report.md`: up to a page on how you traced the cells, how you checked the result, and how accurate you think it is.

The aim is at least 97% of the end cells with the right ancestor in each film.
