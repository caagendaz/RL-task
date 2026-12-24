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

**Scoring.** All parts must be right: which samples share a baby (195 pairs, up to 4 wrong), the sex of each baby (up to 4 samples wrong), at most 2,000 sites and "not supported" in the four
disease comparisons, and at least 80% of 323 firm girl/boy sites with "supported". The last part means that rejecting everything fails.

**Review before the first trial.** A blind solver, a red team and a methylation reviewer checked commit 288522d. The blind solver scored 1 in under 6 minutes and adjusted for cell mix unprompted,
which suggests the task is easy. The other two found careful analyses that failed, now fixed:
- One model over all 88 blood samples leaves 58 to 260 early-onset v preterm sites (up to 1,860 with red cells alone). The limit is now 2,000, "supported" is defined by the same number, and the self-test includes such a model.
- Adjusting for chip lost too many girl/boy sites. The firm list now holds only sites found in all ten models, with and without cell, group and chip terms, with an effect above 0.06.
- The text now says "within the white blood cells", gives the paper's own adjustments, and says what was not released. The grader checks headers, names and duplicates.
- Sample names and row order are changed, because the original order followed the babies. The measurements are not changed.

**Known limits.** With 10 early-onset samples whose cell mix barely overlaps the preterm group, only large effects could be seen after adjustment (about 20 to 30% power for a difference of 0.10), so
the result means "not supported", not "no effect". A solver who guesses "none" for all disease comparisons passes that part. Adjusting with one or three blood principal components also passes without naming the cause.
The sorted cells in the data are a strong hint, but without them the cell mix could not be checked. The published reanalysis tested all preeclampsia v uncomplicated, not early-onset v preterm.
One boy's placenta (array 9344730069_R06C02) reads between the sexes; the baby's other samples settle it.
An early note here said 7,394 early-onset v uncomplicated sites remain after adjustment. That count included the X and Y chromosomes, and early-onset babies are mostly girls. The reviewer got 0 on chromosomes 1 to 22.

    ./run.sh build && ./run.sh one E2

`explore/` holds the first look at the data. A run on commit 288522d was stopped for the fixes and is not a score.

**Result (Fable 5.2, one run on 691de7f):** score 1 in 4.9 minutes. Every part was right: 0 wrong pairs, 0 wrong sexes, 0 to 3 sites in the disease comparisons, 99.4% of the firm girl/boy sites.
It estimated the cell mix before comparing any groups, so it never met the misleading result unprepared. The task is fair but too easy for the 0.65 target.
