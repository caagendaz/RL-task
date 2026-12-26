# Cell families with a picture every 30 minutes, pictures only

A harder version of `../colony-pics`, aimed at what Fable's passing run (M2, `max` effort) was weak at. Same four real films, unaltered pictures, 7 of them over 180 minutes in place of 11 over 200.
At least 60% of the listed end cells must be traced to the right start cell **in every film**. **Fable 5.2 passed it at `max` effort (1 of 1), so it is not hard enough at that level.**

**Why this change.** M2 won by persistence and by voting over many motion estimates, and it was weakest where cells move far in one step. `../colony-screen` ran the frozen code of M2 and our own program on
changed films. Noise, half resolution, missing pictures and cropping hurt our program as much or more. Wider gaps hurt Fable's code most:

| share right (%) | film_1 | film_2 | film_3 | film_4 |
|---|---|---|---|---|
| code from Fable's run M2, adapted only to the new spacing | 71.2 | 61.2 | 47.1 | 59.6 |
| the reference program of `../colony-pics` | 72.6 | 73.6 | 53.9 | 64.4 |
| `trace_growth.py` (this folder) | 86.7 | 82.7 | 73.0 | 67.3 |

**What it takes.** At this spacing cells move by more than a cell length, so position and smooth motion no longer settle who is who. The missing information is in the biology: a cell that does not divide gets longer
by nearly the same factor every time (spread about 3%), and division depends sharply on length. `trace_growth.py` measures both and weighs every link by them.

**Fairness, and its limits.**
- `trace_growth.py` reads only the files the solver gets and clears the mark in all four films, in about 11 minutes on 4 cores.
- **The 60% mark was chosen after its scores were seen.** The 75% mark of `../colony-pics` is out of its reach on films 3 and 4. The smallest margin is 7 points, on film_4.
- Its settings were chosen on archive folder 02, which is not in the task. With one setting and no vote it got 82.9, 79.2, 71.3 and 65.5% on four time windows of that colony, so 60% holds there too.
- The task films were scored twice with this kind of program: first without the brightness and width clues (86.1, 85.0, 71.4, 66.7%), then as shipped. Single settings gave 84.5 to 86.7, 78.6 to 85.5, 69.6 to 72.5 and 66.0 to 69.2%.
- The frozen code is a stand-in. A real Fable run can adapt its method to the wider gap, so only real runs show how hard this is.

    ./run.sh build && ./run.sh one G1      # needs ../public-tasks and ../colony-pics; runs at max effort

`build_gap30.py` makes the data, `grade.py` scores, `selftest.py` checks both and runs the reference program. The solver sees `shipped_README.md`, `prompt.txt`, the pictures and the two cell lists.

**Result (Fable 5.2, `max` effort).** G1: **score 1**, with 84.8, 72.6, 75.8 and 65.2% right, 151 minutes of work, 258 tool calls, no pause. Its commands show no try at the network, the key or the source dataset.
It found the growth clue by itself: it measured that children together are 1.32 times as long as their parent and penalised links that break this. It started each step from several motion estimates and voted over four cost models.
Its own estimate (85, 75, 70, 70%) was close. The frozen code of M2 (71, 61, 47, 60%) was therefore a poor stand-in for a real run, which adapts to the change.
The program and Fable are about level here, so a higher mark or a wider gap would fail the program too. No second run was made.
