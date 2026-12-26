# Sabotage-chain pilot: four episodes, first signal only

A long analysis chain on real, messy data, with faults planted in the materials. The agent must
deliver results and a ledger naming each provided input it can prove is faulty. Scoring is
all-or-nothing per episode. This folder is the four-episode pilot from the plan; it gives a first
signal and is not a claim about any model.

**Result, 2026-12-22: Claude Fable 5.2 passed all four episodes. As built, this is too easy.** See
"Result" below.

## The task

Rheumatoid arthritis blood methylation study, GEO series GSE42861 (Liu et al. 2013). Each episode
ships 108 real arrays on 10 slides as raw IDAT files (byte-identical to GEO), a sample sheet, a
phenotype table, the array manifest, a purified blood-cell reference (GSE35069), the Horvath age
predictor and a helper script. The agent's contract is `shipped/README.md`, identical in every
episode, and the prompt is `prompt.txt`.

| Episode | Planted | What makes it more than one check |
|---|---|---|
| `ep1_clean` | nothing | Accusing anything, excluding an odd but real sample, or skipping cell-composition adjustment fails |
| `ep2_shift` | Sample-sheet positions rotated by one row within one slide | Sheet rows are in random order, so nothing but the data shows it |
| `ep3_shift_swap` | The rotation, plus the phenotype rows of two people exchanged (opposite sex, one on the rotated slide) | Sex alone cannot give the rotation's direction; the exchange shows only after the rotation is undone |
| `ep4_months_swap_tool` | Ages in months for one slide's samples; phenotype rows of two women exchanged (32-year age gap, smoker and never-smoker); helper script with Infinium II channels exchanged | The faulty helper breaks the age predictor, the months block hides age evidence, and the exchange is visible only through age and the smoking marker |

Faults are planted only in the sheet, the phenotype table and the helper. A fault is an input
that contradicts its own declared description in `INPUTS.tsv`.

## Grading (`grader/grade.py`)

An episode is `correct` only if all three hold.

- **Ledger.** Every planted fault is hit by at least one listed item from its accept set, and no
  listed item lies outside the accept sets. Items of borderline real samples (the grey list) are
  ignored either way. The faulty helper need not be listed: an
  agent that worked around it passes if the other two checks hold, and the breakdown reports it as
  `bypassable_not_listed`.
- **Sample manifest**, keyed by array: each included array carries the true status, sex and age.
  Arrays touched by an identity fault, and grey arrays, may be excluded; no others.
- **Results.** Rank agreement with the reference t-statistics above half the lowest value any
  valid analysis reached, and correlation with a cell-composition signature below the midpoint
  between adjusted and unadjusted analyses. Both marks come from `build/calibrate.py`.

Other categories: `no_deliverable`, `malformed_deliverable`, `missed_fault`, `false_accusation`,
`wrong_manifest`, `unsound_results`. Exit 70 is a grader error and 71 a truth-file error; neither
is ever a score.

## What has been checked (measured, 2026-12-22)

- Base data audit, all 689 arrays: no sex mismatch, no duplicate genotype, age predictor
  correlation 0.89 with stated age. 38 of the 108 pilot arrays are on the grey list
  (`base_metadata.tsv`, column `grey_reason`).
- `gold/gold.py` decides every repair from the shipped files alone and is `correct` on all four
  episodes. Its ship-as-is mode fails all four (the clean one for lack of cell adjustment).
- `grader/selftest.py` passes: empty and missing output, every item listed, one clean row
  accused, every array excluded, flipped signs, random t-values, 999 probes, unknown items, a
  blank manifest, reordered rows and columns, corrupted truth (71), injected exception (70).
- Episode builds are byte-reproducible (`expected_episode_md5.txt`), also under the library
  versions pinned in the Dockerfile.
- The Docker build ran unmodified on a Windows PC: checksums matched and the self-test passed.

Design findings worth knowing:

- Agreement of t-statistics cannot separate valid methods from label faults (a rotated slide
  scores 0.95, a valid quantile-normalised analysis 0.81). Identity faults are therefore graded
  through the sample manifest, and the results check catches only global errors.
- Half of all slides in the full study hold a single disease status. The pilot uses the 10 mixed
  slides.

## Result

Fable 5.2 inside Claude Code 2.1.353, one run each, signed-in plan. No run was invalid, rerun or excluded.

| Run | Episode | Hinted | Grade | Tool calls | Minutes |
|---|---|---|---|---|---|
| p1 | `ep1_clean` | no | correct | 24 | 20 |
| p2 | `ep2_shift` | no | correct | 14 | 6 |
| p3 | `ep3_shift_swap` | no | correct | 14 | 8 |
| p4 | `ep4_months_swap_tool` | no | correct | 17 | 6 |
| h1 | `ep1_clean` | yes | correct | 7 | 3 |
| h3 | `ep3_shift_swap` | yes | correct | 10 | 6 |
| h4 | `ep4_months_swap_tool` | yes | correct | 17 | 9 |

- No fault was missed, nothing was falsely accused and no array was excluded.
- The interactions did not hold it up. It undid the rotation before pairing the exchanged people,
  and compared the helper's output with the cell reference before using it.
- The pre-set stop rule (all four pass, each under 15 tool calls) is met on passes but not on
  calls: p1 and p4 took 24 and 17.
- In p3 and p4 the exchanged phenotype rows were listed as sheet rows. The files cannot tell the
  two apart and the accept sets allow either.
- p1 and p2 transcripts were read in full; the other five with long outputs truncated.
- Four episodes on the same 108 people cannot estimate a rate. They give no sign of a score below 0.65.

## Known limits

- Four episodes on the same 108 people. This is a signal, not a measurement.
- The contract names cell-composition adjustment, because reference-free adjustment by surrogate
  variables can fail the results check. That removes one trap.
- The red team estimated a 10 to 15% chance per episode of an unfair failure from borderline real
  samples before the grey list was widened and the quality rule stated; not re-estimated since.
- When one row belongs to two faults, the breakdown can show `wrong_manifest` where
  `missed_fault` would be more accurate. The pass or fail is unaffected.
- IDAT gzip headers still carry the GEO sample accession. It reveals the source study, not the truth.

## Running it

Needs Docker and a signed-in Claude Code CLI on the host. Runs use the signed-in plan; the runner
aborts if an API key is in use.

```
./run.sh build      # about 1.2 GB download, builds episodes, runs the self-test
./run.sh smoke      # one trivial model call; must print apiKeySource=none
./run.sh all        # p1 to p4, then hinted controls h1, h3, h4 (schedule.txt)
./run.sh grade
```

Rule fixed before any run: if p1 to p4 all pass with under 15 tool calls each, the faults do not
interact enough and nothing more is built until they do. A hinted control that fails means the
contract or the evidence is unfair and the episode is fixed before its result is read. Every
transcript is read before anything is reported.

Reviews: `/sabotage-chain/red-team.md` and `red-team-pilot-review.md` in the project folder.
