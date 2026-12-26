# Methylation in newborns after preeclampsia: analysis task

You are working in `/workspace` on a Linux machine with no network access and @MEM@ GB of memory. A process that goes over
the memory limit is killed. `python3` is installed with numpy, pandas, scipy, scikit-learn and matplotlib. Nobody is available to answer questions.

A hospital study collected tissue at birth from pregnancies with early-onset or late-onset preeclampsia, normotensive fetal growth restriction, normotensive
preterm birth, and no complications. DNA methylation was measured on Illumina 450K arrays in umbilical cord white blood cells (UC-WBC), placenta and
umbilical vein endothelial cells (HUVEC). The authors compared early-onset preeclampsia
with preterm birth in UC-WBC, adjusting for weeks of pregnancy and total leukocyte count. They reported 5,001 sites that differ after a filter on effect size, and
proposed that preeclampsia changes the methylation of the newborn's white blood cells. Weeks of pregnancy and leukocyte counts were not released. Use the data
to find out in which comparisons methylation within the white blood cells differs, and at which sites.

## Data, in `/workspace/data/`

- `methylation.npy`: methylation from 0 to 1, one row per site and one column per sample, float32.
- `samples.csv`: the samples in column order: `sample`, `array` (chip and position), `tissue`, `group`.
- `sites.csv`: the sites in row order: `site`, `chromosome`, `position` (hg19), `gene`.
- `sorted_cells.npy` and `sorted_cells.csv`: the same sites in 62 samples of sorted cells from the cord blood of healthy term newborns, from another study.
  Sites that study did not report are NaN.

## What to deliver, in `/workspace/output/`

1. `babies.csv` with columns `sample,baby,sex` and a row for all 245 samples. The study sheet does not say which samples come from the same baby. Give samples
   from one baby the same label in `baby`, with any labels you like and a label of its own for a baby with one sample. `sex` is the baby's sex, `boy` or `girl`.
2. One file for each of the five comparisons below, with one column `site`: the sites on chromosomes 1 to 22 at which methylation within the babies' white
   blood cells differs between the two sets of babies, at a false discovery rate of 5%, without a filter on effect size.
   - `early_v_preterm.csv`: early-onset preeclampsia against preterm birth
   - `all_preeclampsia_v_uncomplicated.csv`: early-onset and late-onset preeclampsia together against uncomplicated
   - `late_v_uncomplicated.csv`: late-onset preeclampsia against uncomplicated
   - `growth_restricted_v_uncomplicated.csv`: fetal growth restriction against uncomplicated
   - `girls_v_boys.csv`: girls against boys, in all five groups together
3. `conclusions.json`: an object with the five file names above, without `.csv`, as its keys. Each value is `"supported"` if your analysis finds more than
   2,000 such sites and `"not supported"` if it finds fewer. A few scattered sites can depend on the choice of model, so they do not count as support.
4. `report.md`: up to a page on what you did, what you checked, and what you conclude about the authors' proposal.
