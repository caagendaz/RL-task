# Experiment: the colony-pics films cut to a side strip

Not a task yet. The strip leaves out the centre of the colony, so cells drift in from outside the picture and others leave it. Each end cell is answered with its start cell or with `outside`.
In `../colony-pics`, families that partly left the picture were the only kind of cell on which our program beat Fable's passing run (60 against 51%, 65 cells).

    python3 build_crop.py <raw_dir> <data_dir> <key.json> side

`side` leaves 15 to 27% of the end cells with an ancestor outside, `narrow` 67 to 82%.
First try of our program adapted to `side`, one evening's scratch code: 72.7, 78.1, 87.0 and 88.6% with human outlines, and 63.5, 80.3, 80.7 and 76.9% from the pictures alone. Whether the strip hurts Fable's method more than ours is not known yet.
