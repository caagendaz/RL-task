# Evolution of one patient's cancer: analysis task

You are working in `/workspace` on a Linux machine with no network access and about 14 GB of memory. `python3` is installed
with numpy, pandas, scipy, statsmodels and scikit-learn. Nobody is available to answer questions.

One patient had three separate regions of the primary tumour sequenced (`primary_1`, `primary_2`, `primary_3`), and one sample from
each of three metastases (`liver`, `lung`, `node`), plus normal blood (`normal`). Each tumour sample is a mixture of normal cells
and one or more tumour cell populations. Work out the copy number of the tumour cells, how the populations are related, and how the
cancer spread.

## Data, in `/workspace/data/`

- `het_snps.tsv.gz`: read counts at inherited heterozygous SNPs on the autosomes (GRCh37). `<sample>_ref` and `<sample>_alt` are
  the reads with the reference and the alternative allele. `gc` is the local GC content. The SNPs are not phased.
- `somatic_mutations.tsv.gz`: candidate somatic point mutations from a permissive caller. No filter has been applied. For each
  sample there is the total depth and the number of reads with the mutation. `driver_gene` names the known cancer driver mutations.
  These were covered by a deeper panel, and all of them are real.

## What to deliver, in `/workspace/output/`

1. `conclusions.json`:
   - `genome_doubling`: `true` if the whole genome doubled in the common ancestor of all tumour cells, otherwise `false`.
   - `purity`: an object that gives the fraction of tumour cells in each of the six tumour samples.
   - `drivers`: an object with one entry for each `driver_gene`, holding:
     - `timing`: `before_doubling`, `after_doubling_all_cells` (after the doubling, but already in the most recent common ancestor
       of all sampled tumour cells) or `subclonal` (acquired after that ancestor). If there was no doubling, use
       `after_doubling_all_cells` for every mutation that was in the common ancestor.
     - `parent`: for a `subclonal` driver, the most recent earlier `subclonal` driver acquired on the same line of descent, or
       `trunk` if there is none. For the other drivers, `null`.
     - `lost_in`: a list of the samples in which all tumour cells descend from a cell that had the mutation, but none has it now. Use
       `[]` if there are none.
   - `metastases`: an object with `liver`, `lung` and `node`, each holding:
     - `founding_clones`: how many separate arrivals of tumour cells founded it.
     - `source`: where they came from: `primary`, `liver`, `lung` or `node`.
     The cancer started in the primary tumour. Choose the history with the fewest movements between sites that explains the data.
   - `losses`: an object with `4q`, `9p` and `13q`. Each of these arms lost a copy in some tumour cells but not in all. Give `single` if
     one loss event explains every sample that shows the loss, or `independent` if there must have been more than one event.
2. `report.md`: up to a page on the history you inferred, the evidence for it, and what remains uncertain.
