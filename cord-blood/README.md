# Newborn blood after preeclampsia

A task on real, unaltered public data. Nothing is planted. It is hard in three ways at once: the samples are not what their label suggests, each step feeds the next, and the
published hypothesis is not supported by the data.

- Data: GSE103253 (Herzog et al. 2017, 245 arrays), sorted cord blood cells from GSE68456, site positions from GPL13534.
- Published claim: 5,001 sites differ in cord white blood cells between early-onset preeclampsia and preterm birth.
- Published reanalysis (medRxiv 10.1101/2025.06.09.25329270, PubMed 41543303): no sites for all preeclampsia v uncomplicated after adjusting for cell types.

| Sites at 5% FDR, blood, chromosomes 1 to 22 | Simple test | Adjusted for cell mix |
|---|---|---|
| Early-onset v preterm (10 v 16) | 86,695 | 0 |
| All preeclampsia v uncomplicated (23 v 25) | 20,278 | 0 |
| Late-onset v uncomplicated (13 v 25) | 0 | 0 |
| Growth restricted v uncomplicated (24 v 25) | 0 | 0 |
| Girls v boys (45 v 43) | 9,854 | 11,005 |

**Why.** By estimate, nucleated red cells make up 70% of the early-onset samples, 29% of the preterm ones and 19% of the uncomplicated ones.

**Scoring.** All parts must be right: which samples share a baby (195 pairs, up to 4 wrong), the sex of each baby (up to 4 samples wrong), at most 100 sites and "not supported" in the four
disease comparisons, and at least 90% of 722 firm girl/boy sites with "supported". The last part means that rejecting everything fails.

**Fairness.** The zeros hold with M or beta values, plain or moderated t-tests, seven cell types, and one or two reference-free components (up to 1 site). Adjusting for red cells alone leaves at most 1.
The cell mix nearly separates early-onset from preterm, so the result means "these data do not support a difference", not "there is none", and the question is worded that way.
Early-onset v uncomplicated is left out because 7,394 sites remain that may reflect weeks of pregnancy, which the public files do not give.
The sorted cells are listed in the task text without saying what they are for. That may prompt the right step, but without them a solver could not check the cell mix directly.
One boy's placenta (GSM2759051) reads between the sexes; the baby's other samples settle it.

    ./run.sh build && ./run.sh one E1

`explore/` holds the first look at the data. Results: none yet.
