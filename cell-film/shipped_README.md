# Cell families in two films: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is installed
with numpy, pandas, scipy, scikit-learn, matplotlib and Pillow. You can open PNG images to look at them. Nobody is available to
answer questions.

Two films show living, unstained human HeLa cells on glass (differential interference contrast, 63x). Each has 84 frames, taken
every 10 minutes. Cells move, touch, round up and divide. Work out which cell at the start each cell at the end came from, and when it
was born.

## Data, in `/workspace/data/film_1/` and `/workspace/data/film_2/`

- `frame_000.png` to `frame_083.png`: the frames, 512 by 512 pixels.
- `start_cells.csv`: the cells to consider in `frame_000.png`, each with a point inside the cell (`x` to the right and `y` down, in
  pixels from the top left).
- `end_cells.csv`: the cells to trace in `frame_083.png`, in the same format.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: an object with `film_1` and `film_2`. Each holds one entry for every cell in that film's `end_cells.csv`, for
   example `"E1": {"ancestor": "S1", "born_frame": 40}`.
   - `ancestor`: the start cell it is, or descends from.
   - `born_frame`: the number of the first frame in which this cell and its sister are two separate cells. Use the most recent division if there
     was more than one, and `null` if the cell did not arise from a division during the film.
2. `report.md`: up to a page on how you traced the cells, how you checked the result, and which links are least certain.
