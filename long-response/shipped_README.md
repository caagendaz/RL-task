# LPS response in two populations: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is installed with
numpy, pandas, scipy, statsmodels, scikit-learn and matplotlib. Nobody is available to answer questions.

## The study

Blood was drawn from 99 adults in south-west Uganda: Batwa, who were rainforest hunter-gatherers until recently, and Bakiga, who are
farmers. Peripheral blood mononuclear cells (PBMCs) from each donor were cultured for four hours in three conditions and then
sequenced (single-end RNA-seq):

- `CTL`: medium alone, the unstimulated state;
- `LPS`: lipopolysaccharide, a bacterial stimulus;
- `GARD`: gardiquimod, a viral-like stimulus, sequenced later in a second batch.

Not every donor has every condition. The aim here is the response to LPS, which means the change from the unstimulated state within
a donor, and how it differs between the populations and the sexes.

## Data, in `/workspace/data/`

- `gene_coverage.tsv.gz`: gene-level read coverage, 63,856 genes by 240 samples, as released by the recount3 project. Columns are
  sample titles.
- `samples.tsv`: one row per sample, as the submitters deposited it: `run`, `geo_sample`, `title`, `donor`, `population`, `sex`,
  `treatment`, `flowcell` (`1` to `5` for the first batch, `run…` for the second), `admixture`, `fraction_assigned`, and the
  donor's blood-cell proportions by flow cytometry (`proportion_cd14` and so on).
- `genes.tsv`: `gene_id`, `symbol`, `chromosome` and `gene_type` for each row of the coverage table.

## Definitions

Use these exactly, so that your numbers can be checked. All tests are two-sided. "BH" is the Benjamini-Hochberg adjustment over
the expressed genes.

1. **CPM** of a gene in a sample: 1,000,000 × coverage ÷ the sample's total coverage over all 63,856 genes. **Expression** is
   log2(CPM + 1).
2. **Main samples**: the CTL and LPS samples on flowcells `1` to `5`.
3. **Expressed genes**: genes with CPM above 5 in more than half of the main samples. This set is fixed: do not recompute it after
   leaving samples out.
4. **Candidate pairs**: donors with both a CTL and an LPS main sample. **Pairs** are the candidate pairs whose two samples are fit
   for estimating that donor's response. Definitions 5 to 8 use the pairs only.
5. A gene's **response** in a pair is LPS expression minus CTL expression. Its **mean response** is the mean over pairs.
6. **Induced genes**: mean response above 1 and BH-adjusted p below 0.05 in a one-sample t-test of the responses against zero.
   **Repressed genes**: the same with mean response below −1.
7. **Signature**: the 200 expressed genes with the largest absolute mean response. A donor's **magnitude** is the mean over the
   signature genes of the response, with the sign flipped for genes whose mean response is negative.
8. **Group comparisons** use Welch's t-test (unequal variances): Batwa against Bakiga, and female against male by the recorded sex.
   For magnitudes there is one test. For genes there is one test per expressed gene, followed by BH.
9. **Candidate baseline samples**: the CTL main samples, one per donor, whether or not the donor has an LPS sample. **Baseline
   samples** are the candidate baseline samples that are fit to represent their donor's unstimulated state. **Baseline expression**
   is compared between groups, as in definition 8, over the baseline samples.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`, one object with these keys:

   | Key | Value |
   |---|---|
   | `n_samples`, `n_donors` | samples and donors in `samples.tsv` |
   | `n_ctl_lps_samples`, `n_expressed_genes`, `n_candidate_pairs` | from definitions 2 to 4 |
   | `pair_donors` | list of the donors that make up your pairs |
   | `n_pairs`, `n_pairs_batwa`, `n_pairs_bakiga`, `n_pairs_female`, `n_pairs_male` | pairs, in total and by recorded population and sex |
   | `n_induced`, `n_repressed` | definition 6 |
   | `top5_induced` | the five `gene_id`s with the largest mean response, largest first |
   | `lfc_IL6`, `lfc_TNF`, `lfc_IL1B` | mean response of these three genes; for `TNF` use the `gene_id` on `chr6` |
   | `median_magnitude`, `sd_magnitude` | over pairs; standard deviation with n − 1 |
   | `strongest_donor` | donor with the largest magnitude |
   | `most_variable_gene` | the expressed `gene_id` whose response has the largest variance across pairs |
   | `magnitude_p_population`, `stronger_population` | p-value for magnitude, Batwa against Bakiga; then `Batwa`, `Bakiga`, or `neither` if p is 0.05 or more |
   | `n_genes_response_differs_by_population` | expressed genes whose response differs between the populations, BH-adjusted p below 0.05 |
   | `magnitude_p_sex`, `stronger_sex` | the same for sex: `female`, `male` or `neither` |
   | `magnitude_cd14_rho`, `magnitude_cd14_p` | Spearman correlation of magnitude with `proportion_cd14` as given, and its p-value |
   | `n_candidate_baseline_samples` | definition 9 |
   | `baseline_donors` | list of the donors whose CTL sample is among your baseline samples |
   | `n_baseline_samples`, `n_baseline_batwa`, `n_baseline_bakiga` | baseline samples, in total and by recorded population |
   | `n_baseline_genes_differ_by_population` | expressed genes whose baseline expression differs between the populations, BH-adjusted p below 0.05 |
   | `baseline_IL6_higher_in`, `baseline_TNF_higher_in`, `baseline_IL1B_higher_in` | for that gene's baseline expression: `Batwa`, `Bakiga`, or `neither` if its unadjusted p is 0.05 or more |
   | `n_baseline_sex_genes_autosomal`, `n_baseline_sex_genes_x` | expressed genes whose baseline expression differs between the sexes, BH-adjusted p below 0.05, on chromosomes 1 to 22 and on X |

2. `report.md`: up to two pages on what you did, how you chose your pairs and baseline samples, what you conclude about the LPS response in the
   two populations, and how sure you are.
