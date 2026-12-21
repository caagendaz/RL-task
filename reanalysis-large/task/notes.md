# Notes on the authors' analysis

These points are not stated in the paper and cannot be derived from the data.

1. Each comparison was fitted on its own. For a comparison of two groups, DESeq2 was run on the
   six samples of those two groups only (design `~ group`, default settings, Wald test), not on a
   model containing all 12 samples.
2. No genes were removed before fitting. All genes in the annotation were passed to DESeq2 and
   `results()` was called with its defaults, so independent filtering decides which genes get an
   adjusted p-value. A gene whose adjusted p-value is `NA` is not differentially expressed.
3. Gene-level counts were fragments (read pairs) assigned to exons and summarised per gene with
   featureCounts defaults. Reads that map to more than one place or overlap more than one gene
   were not counted.
4. "Adapter removal and quality control" was the sequencing provider's standard read cleaning.
   Its exact settings are not published. Any standard adapter and quality trimming of the paired
   reads is acceptable; the tolerances allow for it.
5. The three comparisons used in the questions are:
   - ATP effect in wild type: WT with ATP against WT without ATP.
   - ATP effect in the NTT1 strain: NTT1 with ATP against NTT1 without ATP.
   - Strain effect: NTT1 without ATP against WT without ATP.
   A positive log2 fold change means higher expression in the first-named group.
6. "Up" and "down" refer to the sign of the log2 fold change among differentially expressed
   genes. No fold-change threshold was applied.
