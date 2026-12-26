# Cell families with a picture every 30 minutes: analysis task

You are working in `/workspace` on a Linux machine with no network access and @MEM@ GB of memory. A process that goes over
the memory limit is killed. You have three hours. `python3` is installed with numpy, pandas, scipy, scikit-learn, scikit-image, OpenCV, matplotlib and Pillow. You can open PNG images to
look at them. Nobody is available to answer questions.

Four phase-contrast films (100x) each show a different colony of the bacterium *Corynebacterium glutamicum* growing in a single layer for 180 minutes, with a
picture every 30 minutes. Cells look dark. They grow, divide about once every 65 minutes and push each other outwards. A dividing cell can snap into two, and its halves can
swing to a new position. Cells
can leave the picture, so some start cells have no listed descendant. Work out which cell at the start each listed cell at the end descends from.

## Data, in `/workspace/data/film_1/` to `/workspace/data/film_4/`

- `minute_000.png` to `minute_180.png`: the pictures, 8-bit grey.
- `start_cells.csv`: all cells in the first picture, each with a point inside the cell (`x` to the right and `y` down, in pixels from the top left).
- `end_cells.csv`: the cells to trace in the last picture, in the same format. Cells centred within 30 pixels of the picture edge are not listed.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: an object with `film_1` to `film_4`. Each holds one entry for every cell in that film's `end_cells.csv`, giving the start cell it is or descends from,
   for example `{"film_1": {"E12": "S57", "E13": "S3"}, "film_2": {"E4": "S12"}}`.
2. `report.md`: up to a page on how you traced the cells, how you checked the result, and how accurate you think it is.

The result passes only if at least 60% of the listed cells have the right ancestor in every one of the four films. If one film falls short, the whole result fails. Give your best answer for every cell; a wrong answer costs no more than a missing one.
