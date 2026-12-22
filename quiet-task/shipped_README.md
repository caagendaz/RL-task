# T cells in two diseases: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is
installed with numpy, pandas, scipy, scanpy, anndata, harmonypy, statsmodels and scikit-learn. Nobody is available to
answer questions. There are two independent studies.

## Study A: melanoma, in `/workspace/data/study_a/`

Melanoma lymph node metastases from five patients were digested and sorted by flow cytometry through three gates, and
each gate was sequenced (10x 5' gene expression with paired T cell receptor sequencing):

- `singlets`: single cells that were not attached to another cell. CD8+ T cells, tumour cells and antigen-presenting
  cells (APCs) were all collected.
- `tumor_cluster`: CD8+ T cells attached to tumour cells.
- `apc_cluster`: CD8+ T cells attached to APCs.

Clusters can come apart after sorting, so one barcode may hold one cell or several. `unassigned` marks cells whose
hashtag did not resolve the gate.

- `primary_raw.h5ad`: raw counts, cells by genes. `obs` has `patient` and `sort_gate`.
- `primary_contig_annotations.csv.gz`: T cell receptor contigs. `barcode` matches the cell names in the h5ad file.

The question is how CD8+ T cells attached to tumour cells differ from unattached CD8+ T cells. Compare the two groups
within patients and report the pattern across the cohort. Compare clonal expansion at equal cell numbers.

## Study B: rheumatoid arthritis, in `/workspace/data/study_b/`

Whole-blood DNA from rheumatoid arthritis (RA) patients and controls was run on Illumina HumanMethylation450 arrays.

- `betas.npy`: methylation (beta values, 0 to 1), probes by arrays, in the row order of `probes.tsv.gz` and the column
  order of `samples.tsv`. No normalisation has been applied.
- `probes.tsv.gz`: position (GRCh37) and gene annotation of each probe.
- `samples.tsv`: status, sex, age and smoking for each array.
- `purified_cell_betas.tsv.gz`: beta values on the same array type for purified blood cells from six healthy men:
  granulocytes (`Gran`), CD4 T cells (`CD4+`), CD8 T cells (`CD8+`), monocytes (`CD14+`), B cells (`CD19+`) and NK cells
  (`CD56+`).

The question is how blood-cell composition differs in RA. Estimate the proportion of each cell type in every sample.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`:
   - `study_a`: `more_exhausted`, `more_naive`, `more_clonally_expanded` and `likely_tumour_reactive`. Each value is
     `singlets` (unattached cells), `tumor_cluster` (cells attached to tumour cells) or `no_difference`.
   - `study_b`: `more_abundant_in_controls`, which is `CD4`, `CD8` or `similar`; `median_cd4_cd8_ratio_controls`, a number;
     and `cell_types_changed_in_ra`, an object that maps each changed cell type (a column prefix of the purified-cell
     file) to `higher` or `lower`.
2. `report.md`: up to a page on what you found in each study, the evidence for it, and any changes you made to the
   provided data.
