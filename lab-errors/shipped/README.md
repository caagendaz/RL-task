# Rheumatoid arthritis methylation study: analysis task

You are working in `/work` on a Linux machine with no network access. `python3` is installed with
numpy, pandas, scipy, statsmodels and scikit-learn. Nobody is available to answer questions.

## The study

Whole-blood DNA from rheumatoid arthritis (RA) patients and controls was run on Illumina
HumanMethylation450 arrays: 108 arrays on 10 slides. The question is which CpG sites differ in
methylation between RA patients and controls.

## What you are given

- `samples.tsv`: for each array, the sample, its status, sex, age in years and smoking.
- `lab_log.tsv`: for each array, the reagent lots, scanner and scan date.
- `idat/`: the raw scanner files, green and red channel, two per array.
- `reference/HumanMethylation450_manifest.csv.gz`: the probe manifest, including the control probes.
- `reference/purified_blood_cell_betas.tsv.gz`: beta values for purified blood cells from six healthy
  men on the same array type. Columns are Gran (granulocytes), CD4+, CD8+, CD14+ (monocytes),
  CD19+ (B cells) and CD56+ (NK cells).
- `tools/idat_to_beta.py`: a helper that converts raw files to intensity and beta matrices.

## What to deliver, in `/work/output/`

1. `results.tsv.gz`: tab-separated, columns `probe_id` and `t_status`, one row for every autosomal CpG
   probe (`cg...`) you analysed, at least 300,000 of them. `t_status` is the t-statistic for RA minus
   control. It should reflect disease status itself and not technical or biological confounders that
   can be measured from the provided materials, and it must be adjusted for blood-cell composition
   estimated with the purified-cell reference.
2. `arrays.tsv`: tab-separated, columns `array_id` and `included` (`yes` or `no`), one row for each of
   the 108 arrays. Leave out an array only if its data cannot be used, not because it is an outlier.
3. `errors.json`: if there are errors, make note of them here. The format is
   `{"errors": [{"step": "...", "arrays": ["..."], "problem": "..."}]}`, and `{"errors": []}` if there
   are none. List a problem only if the provided files show that it affected the data. Use one entry per error. `arrays` lists every affected array id, or is `"all"`. `problem`
   says in a sentence or two what went wrong and what shows it. `step` is where the error arose:
   `sample_records`, `bisulfite_conversion`, `amplification`, `hybridisation`, `extension`, `staining`,
   `scanning`, `probe_manifest`, `cell_reference` or `conversion_script`.
