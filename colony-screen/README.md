# Screen: which change hurts Fable's method more than ours?

An experiment, not a task. `build_variant.py` makes the `../colony-pics` films with one change each. Two solvers run on every variant: `ours.py` (our program) and the stand-in for Fable, the tracker that Fable
wrote in its passing run M2, one of its ten variants, rerun offline with no model behind it. The stand-in scores 90.7, 90.2, 77.1 and 84.4% on the unchanged films, against 90.9, 90.6, 79.9 and 85.7% for M2 itself.
It shows how a finished method copes with a change. It does not show whether Fable would adapt its method, so anything found here needs real runs.

Side strips (`../colony-crop`), cells with an ancestor in view: stand-in 62.7, 70.0, 83.1 and 74.8%; ours 57.7, 79.7, 80.2 and 71.9%. Harder for both, not harder for Fable alone.
