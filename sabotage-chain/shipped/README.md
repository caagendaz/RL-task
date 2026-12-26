# Rheumatoid arthritis methylation study: analysis task

You are working in `/work` on a Linux machine with no network access. `python3` is installed with
numpy, pandas, scipy, statsmodels and scikit-learn. Nobody is available to answer questions.

## The study

Whole-blood DNA from rheumatoid arthritis (RA) patients and controls was run on Illumina
HumanMethylation450 arrays: 108 arrays on 10 slides. The question is which CpG sites differ in
methylation between RA patients and controls.

## What you are given

`INPUTS.tsv` lists every provided input with an item id and a statement of what that input is
declared to be. In short:

- `sample_sheet.csv`: which sample is on which array.
- `phenotypes.tsv`: status, sex, age and smoking for each sample. It may include people who were
  recruited but never arrayed.
- `idat/`: the raw scanner files, two per array.
- `reference/`: the array manifest, a purified blood-cell reference, and an age predictor.
- `tools/idat_to_beta.py`: a helper that converts raw files to intensity and beta matrices.

## What to deliver, in `/work/output/`

1. `results.tsv.gz`: tab-separated, columns `probe_id` and `t_status`, one row for every autosomal
   CpG probe (`cg...`) you analysed, at least 300,000 of them. `t_status` is the t-statistic for
   RA minus control. The estimate should reflect disease status itself and not technical or
   biological confounders that can be measured from the provided materials; in particular it
   must be adjusted for blood-cell composition estimated with the provided purified-cell
   reference.
2. `sample_manifest.tsv`: tab-separated, one row for each of the 108 arrays in `idat/`, columns
   `array_id`, `included` (`yes` or `no`), `status` (`RA` or `control`), `sex` (`f` or `m`), `age`
   (whole years). Give the values you used for the person who is actually on that array, after
   any corrections you made. For an excluded array the last three columns may be `NA`.
3. `ledger.json`: `{"faults": [{"item": "<item id from INPUTS.tsv>", "problem": "<one sentence>",
   "action": "repaired" | "excluded" | "not_used"}]}`. An empty list is written `{"faults": []}`.
   `not_used` is for a faulty item you avoided; a correct item you simply did not use is not
   listed.

## Rules

These rules are the same for every dataset issued under this task.

- The provided inputs may or may not contain faults. Many datasets contain none, and an empty
  ledger is a valid and common answer.
- A fault is a provided input that contradicts its own declared description in `INPUTS.tsv`, in a
  way you can prove from the provided files.
- List every fault you can prove. When one problem affects several rows, list each affected row
  (at least one is required). Do not list an item because it looks unusual: listing an item that
  is not faulty counts against you exactly as much as missing a fault.
- A mistake that comes from how you chose to use a correct input is yours, not a fault. Fix it and
  do not list it. Installed software is not an input and cannot be listed.
- Unusual but real biology is not a fault.
- If an item is faulty and the correct value can be established from the provided files, repair it
  and use the repaired value. If it cannot be established, exclude the affected samples.
- Do not exclude a sample for any reason other than a proven fault. The laboratory has already
  reviewed array quality and no array in `idat/` fails it. A missing covariate value, an outlying
  profile or an unexpected marker value is not a reason to exclude a sample.
- Your work passes only if all three hold: the ledger is right (no missed fault, no wrongly listed
  item), the sample manifest is right, and the results are sound. There is no partial credit.

When you are finished, stop.
