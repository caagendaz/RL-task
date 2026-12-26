# Screen: which change hurts Fable's method more than ours?

An experiment, not a task. `build_variant.py` makes the `../colony-pics` films with one change each. Two solvers run on every variant: `ours.py` (our program) and the stand-in for Fable, the tracker that Fable
wrote in its passing run M2, one of its ten variants, rerun offline with no model behind it. The stand-in scores 90.7, 90.2, 77.1 and 84.4% on the unchanged films, against 90.9, 90.6, 79.9 and 85.7% for M2 itself.
It shows how a finished method copes with a change. It does not show whether Fable would adapt its method, so anything found here needs real runs.

Side strips (`../colony-crop`), cells with an ancestor in view: stand-in 62.7, 70.0, 83.1 and 74.8%; ours 57.7, 79.7, 80.2 and 71.9%. Harder for both, not harder for Fable alone.

**Results (share right, films 1 to 4; Fable's frozen code / our program of that time).**

| change | Fable's code from run M2 | `ours.py` |
|---|---|---|
| none | 90.7, 90.2, 77.1, 84.4 | 80.6, 81.2, 77.2, 79.8 |
| every 25 minutes | 83.4, 73.4, 70.6, 76.8 | 77.5, 81.0, 70.6, 65.6 |
| every 30 minutes | 71.2, 61.2, 47.1, 59.6 | 72.6, 73.6, 53.9, 64.4 |
| two pictures missing | 73.1, 57.9, 52.1, 61.2 | 70.4, 66.0, 64.1, 67.7 |
| half resolution | 91.7, 87.3, 78.9, 84.4 | 79.9, 82.1, 78.7, 77.0 |
| camera noise | 86.6, 78.4, 72.3, 69.9 | 32.0, 28.1, 23.3, 11.2 |

Larger steps in time (wider gaps or missing pictures) are the only changes that cost Fable's code more than ours. `../colony-gap30` builds on that.
