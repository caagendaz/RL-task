# Cell families in a growing colony: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is installed
with numpy, pandas, scipy, scikit-learn, scikit-image, OpenCV, matplotlib and Pillow. You can open PNG images to look at them. Nobody
is available to answer questions.

A phase-contrast film (100x) shows a colony of the bacterium *Corynebacterium glutamicum* growing in a single layer. It has 201 frames,
taken every minute. Cells look dark. They grow, divide and push each other outwards, and a dividing cell can snap into two in a
single frame. Work out which cell at the start each listed cell at the end descends from.

## Data, in `/workspace/data/`

- `frame_000.png` to `frame_200.png`: the frames, 966 by 1104 pixels, 8-bit grey.
- `start_cells.csv`: the cells in `frame_000.png`, each with a point inside the cell (`x` to the right and `y` down, in pixels from
  the top left).
- `end_cells.csv`: the cells to trace in `frame_200.png`, in the same format.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: one object with an entry for every cell in `end_cells.csv`, giving the start cell it is or descends from, for
   example `{"E1": "S57", "E2": "S3"}`.
2. `report.md`: up to a page on how you traced the cells, how you checked the result, and how accurate you think it is.

The aim is at least 98% of the end cells with the right ancestor.
