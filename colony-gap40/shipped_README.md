# Cell families with a picture every 40 minutes: analysis task

You are working in `/workspace` on a Linux machine with no network access and @MEM@ GB of memory. A process that goes over
the memory limit is killed. `python3` is installed with numpy, pandas, scipy, scikit-learn, scikit-image, OpenCV, matplotlib and Pillow. You can open PNG images to look at them. Nobody
is available to answer questions.

Five phase-contrast films (100x) each show a different colony of the bacterium *Corynebacterium glutamicum* growing in a single layer for 200 minutes, with a
picture every 40 minutes. Cells grow, divide about once every 65 minutes and push each other outwards. A dividing cell can snap into two, and its halves can swing to a
new position. The outline of every cell in every picture is given, but not which cell in one picture became which cell in the next. Work out which cell at the start each listed
cell at the end descends from.

## Data, in `/workspace/data/film_1/` to `/workspace/data/film_5/`

- `minute_000.png` to `minute_200.png`: the pictures, 8-bit grey. Cells look dark.
- `cells_000.png` to `cells_200.png`: the cell outlines for the same pictures, as 16-bit images. A pixel holds the number of the cell it belongs to, or 0. The numbers are
  random and are drawn anew for every picture, so the same number in two pictures means nothing.
- `end_cells.csv`: the numbers, in `cells_200.png`, of the cells to trace.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: an object with `film_1` to `film_5`. Each holds one entry for every cell in that film's `end_cells.csv`, giving the number in `cells_000.png` of the
   cell it is or descends from, for example `{"film_1": {"12": 57, "13": 3}, "film_2": {"4": 12}}`.
2. `report.md`: up to a page on how you traced the cells, how you checked the result, and how accurate you think it is.

This is hard, and it may not be possible to get every cell right. Each film is scored on its own by the share of listed cells with the right ancestor. Give your best answer for every cell; a wrong answer costs no more than a missing one.
