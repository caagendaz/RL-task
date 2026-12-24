# Broad task on real, unaltered data (candidate, not built yet)

Study: GSE103253 (Herzog et al. 2017), 245 methylation arrays from newborn blood, placenta and cord vein cells. Nothing is altered or planted.
Published claim: 5,001 sites differ in blood between early-onset preeclampsia and preterm controls.
Published reanalysis (medRxiv 10.1101/2025.06.09.25329270, PubMed 41543303): 24,597 sites for all preeclampsia v controls, none after adjusting for cell types.

Checked here (`explore/`, t-test on M values, BH 5%; cell shares by NNLS on the GSE68456 cord blood reference):

| Blood comparison | Sites, unadjusted | Sites, adjusted for cell shares |
|---|---|---|
| Early-onset v preterm (10 v 16) | 86,693 | 0 |
| Early-onset v uncomplicated (10 v 25) | 124,948 | 7,394 |
| All preeclampsia v uncomplicated (23 v 25) | 19,921 | 0 |
| Late-onset v uncomplicated (13 v 25) | 0 | 0 |

Estimated nucleated red cells: 70% in early-onset, 29% in preterm, 19% in uncomplicated. The samples are labelled as white cells.
Samples from the same baby can be matched across tissues from the arrays alone: 195 pairs, all with the same group label.

Fairness limits: cell shares nearly separate the groups, so "0 after adjustment" means the data does not support the claim, not that no effect exists.
The 7,394 sites left against uncomplicated births may reflect gestational age, which the public files do not give. Neither may be used as a yes/no key without that wording.
