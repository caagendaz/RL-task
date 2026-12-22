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
2. `errors.json`: if there are errors, make note of them here, and base your conclusions on the corrected data. The format
   is `{"errors": [{"file": "...", "field": "...", "affected": ["..."], "problem": "..."}]}`, and `{"errors": []}` if there
   are none. An error is a recorded value that the provided files show to be wrong; noise and ordinary quality limits are
   not errors. `field` is the column name, `affected` lists the values, cells or genes concerned, and `problem` says in a
   sentence or two what is wrong and what shows it.
3. `report.md`: half a page on what you found.
