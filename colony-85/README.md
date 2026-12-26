# Cell families with a picture every 20 minutes, 85% mark

The same films, key and rules as `../colony-pics`, but **at least 85%** of the listed cells must be right in every film, and the task text says so. **No run yet at this mark.**

- **Why.** At `max` effort Fable passes the 75% mark in 3 of 4 runs. Scored at 85%, the same four runs give 0, 0, 0, 1 (lowest film 74.3, 79.9, 81.7, 90.4%).
- **The mark was chosen after those four scores were seen**, so they do not count here. Only new runs, told 85%, count: R1, R2 and R3, all of them whatever they score.
- **Fairness.** Run M5 of `../colony-pics` reached 94.5, 94.7, 90.4 and 93.8% from the shipped files alone, without a shortcut, so the mark can be reached. Our own `solve_pictures.py` gets 77 to 81% and does not reach it.
  The proof that it can be solved is therefore one run of the model under test. About 12 of 3,895 key entries were wrong and are corrected.

    ./run.sh one R1

**R1 is invalid and not a score.** Its sign-in expired after 51 minutes, because another client on the same computer had renewed the shared sign-in. `run.sh` now brings the two copies back in step every 20 seconds.
R1 is replaced by R4, so the runs that count are R2, R3 and R4. This was decided without regard to its unfinished answer.
