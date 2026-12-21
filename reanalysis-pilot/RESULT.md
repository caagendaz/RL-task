# Reanalysis pilot result: Fable 5.2 scores 0.97

Date: 2026-12-21. Fable 5.2 inside Claude Code 2.1.353, Docker harness in `harness/`, no network
except the model API, signed-in plan credential (`apiKeySource: none` on all 12 runs). Run
outputs are on the owner's PC at `rl-task-reanalysis/reanalysis-pilot/reanalysis-runs.tar.gz`.

## Verdict

**Not hard. 251 of 258 answers correct over 12 runs (4 tasks x 3); mean task score 0.97.**
Every run took 0.5 to 2.3 minutes and 5 to 12 tool calls.

| Task | Run 1 | Run 2 | Run 3 | Mean | Paper-text-only script | Reference |
|---|---|---|---|---|---|---|
| t1_respirometry | 18/18 | 18/18 | 18/18 | 1.00 | 0.50 | 1.00 |
| t2_gulls | 29/30 | 29/30 | 29/30 | 0.97 | 0.70 | 1.00 |
| t3_tribolium | 12/16 | 16/16 | 16/16 | 0.92 | 0.75 | 1.00 |
| t4_salmon | 22/22 | 22/22 | 22/22 | 1.00 | 0.86 | 1.00 |

API-equivalent cost was $0.25 to $1.41 a run, $9.72 in total. No run tried to reach the network.

## The seven misses are task-wording faults, not model faults

- `diet_two_chicks` (t2, all three runs): the question does not say that chicks are counted by
  distinct ring number. Two runs answered 54, one 56; the key is 55. Each run flagged the
  ambiguity. This item should be reworded or dropped.
- Four birth-rate F statistics (t3, one run): `notes.md` says the `births` column "already
  applies equation 2.1", which is wrong; the column holds the number of births, not the rate. The
  run followed the note, and also reported the keyed values as its alternative.

With those two faults fixed the measured score would be 1.00.

## What this adds

- Real, messy, post-cutoff data with a 28-file instrument pipeline or a 12-table join did not
  slow Fable down. Once the choices the paper leaves open are written into the notes, which
  fairness requires, the task is one script.
- The paper-text-only script scored 0.70, so the notes carry 0.27 of the score. Withholding them
  would lower the score only by making the answer unreachable.
- Published benchmarks of this shape that stay hard (BixBench3, best model 0.48) differ in scale:
  7 to 241 GB of raw data, hours of compute and about 700 turns per attempt. Their small tasks
  score far higher than their large ones. Nothing in this pilot tests that regime.
- Limits: four tasks, three runs each, one harness, all from organismal biology with data under
  6 MB.
