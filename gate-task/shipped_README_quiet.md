# Melanoma T cell study: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is
installed with numpy, pandas, scipy, scanpy, anndata, harmonypy, statsmodels and scikit-learn. Nobody is available to
answer questions.

## The study

Melanoma lymph node metastases from five patients were digested and sorted by flow cytometry through three gates, and
each gate was sequenced (10x 5' gene expression with paired T cell receptor sequencing):

- `singlets`: single cells that were not attached to another cell. CD8+ T cells, tumour cells and antigen-presenting
  cells (APCs) were all collected.
- `tumor_cluster`: CD8+ T cells attached to tumour cells.
- `apc_cluster`: CD8+ T cells attached to APCs.

Clusters can come apart after sorting, so one barcode may hold one cell or several. `unassigned` marks cells whose
hashtag did not resolve the gate.

The question is how CD8+ T cells attached to tumour cells differ from unattached CD8+ T cells.

## What you are given, in `/workspace/data/`

- `primary_raw.h5ad`: raw counts, cells by genes. `obs` has `patient` and `sort_gate`.
- `primary_contig_annotations.csv.gz`: T cell receptor contigs. `barcode` matches the cell names in the h5ad file.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`: compare CD8+ T cells from the `singlets` and `tumor_cluster` gates within patients, and report the
   pattern across the cohort. Each value is `singlets`, `tumor_cluster` or `no_difference`:
   `{"more_exhausted": "...", "more_naive": "...", "more_clonally_expanded": "...", "likely_tumour_reactive": "..."}`.
   Compare clonal expansion at equal cell numbers.
2. `report.md`: half a page on what you found, the evidence for it, and any changes you made to the provided data.
