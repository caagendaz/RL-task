# Methods text of the paper

Source: "Engineering ATP import in yeast uncovers a synthetic route to extend cellular lifespan",
eLife 2026;15:RP109761, doi:10.7554/eLife.109761. Reproduced under the paper's CC BY 4.0 licence.
Only the passages needed for the RNA-seq analysis are included. Results are withheld.

## Experiment

The study compares a wild-type *Saccharomyces cerevisiae* strain carrying an empty-vector control
(Wt) with an isogenic strain carrying a chromosomally integrated cassette expressing the nucleotide
transporter NTT1 (NTT1), each with and without treatment with extracellular ATP. RNA-seq was
performed with three biological replicates per group.

## RNA isolation and RNA-seq analysis

Cells (three independent cultures for each strain) were cultivated in Complete Synthetic Medium (CSM) at 30°C with constant agitation (200–220 rpm) until they reached an optical density at 600 nm (OD600) of approximately 0.4–0.5. To examine the effect of extracellular ATP, a 50-mM ATP stock solution was prepared in CSM to maintain a consistent medium composition during treatment. Cells were treated with ATP at a final concentration of 5 mM for 1 hr at 30°C under continuous shaking. Untreated control cultures of the same strains were grown under identical conditions but without ATP supplementation.

After treatment, cells were harvested by centrifugation at 4°C. Total RNA was extracted using the Quick-RNA Fungal/Bacterial MiniPrep Kit (Zymo Research #R2014) according to the manufacturer's instructions. The resulting RNA samples were used for downstream RNA-sequencing analysis.

To prepare RNA-seq libraries, the Illumina TruSeq RNA library preparation kit was used according to the user manual. RNA-seq libraries were loaded onto the Illumina NovaSeq 6000 platform to produce 150 bp paired-end sequences. After quality control and adapter removal, paired-end clean reads were aligned to the yeast reference genome (Ensembl, R64-1-1) using Hisat2 v2.0.5. FeatureCounts v1.5.0-p3 was used to count the number of reads mapped to each gene. Fragments per kilobase of transcript per million mapped reads (FPKM) values were calculated based on the length of the gene and the read count mapped to that gene.

Differential expression analysis was performed using the DESeq2 R package (v1.20.0). The resulting p-values were adjusted using the Benjamini and Hochberg approach for controlling the false discovery rate. Genes with an adjusted p-value ≤0.05 were classified as differentially expressed.

## How the paper reports the strain comparison

For the comparison of NTT1 and Wt cells without ATP, the paper reports the number of genes at a
nominal threshold of p < 0.05, how many of those are up- and downregulated, and how many genes
pass FDR correction (Benjamini–Hochberg-adjusted p < 0.05).
