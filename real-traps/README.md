# Real-data analysis traps

Four small public studies, used exactly as published. Nothing is altered, planted or relabelled, and the task text does not mention
errors or pitfalls. In each study the obvious analysis gives a believable answer that the study design does not support. Fable has
to rate seven statements and give one number, and scores 1 only if all eight answers are right (`grade.py`).

| Study | Data | Obvious analysis | What the design calls for |
|---|---|---|---|
| A, transplants | 137 leukaemia patients, Klein and Moeschberger section 1.3 ([KMsurv `bmt`](https://github.com/cran/KMsurv)) | Patients who ever had chronic GVHD against those who never did: hazard ratio 0.42, p = 0.0002 | Chronic GVHD appears from day 76 on, so those patients had to survive that long. Counting them as exposed only from that day gives a hazard ratio of 1.01, p = 0.96 |
| A, relapse by two years | same | One minus Kaplan-Meier, with death in remission censored: 0.364 | Death in remission is a competing event. Cumulative incidence is 0.301 (the plain proportion is 0.299). Accepted range 0.285 to 0.315 |
| B, litters | 24 mice from 6 litters, Mehta et al. 2011 ([labstats `VPA`](https://github.com/cran/labstats)) | The 24 pups as replicates for the mother's injection: p = 0.030 | The mothers were injected, so there are 3 litters per group: two-sided p from 0.06 to 0.20 across litter-aware methods. The full 14-litter dataset shows no VPA effect (p = 0.63, Lazic and Essioux) |
| C, populations | 208 HapMap arrays, GSE5859 ([genomicsclass](https://github.com/genomicsclass/GSE5859)) | CEU against ASN: 70% of genes differ at FDR 5% | Almost all CEU arrays were run in 2002 to 2004 and all ASN arrays in 2005 to 2006. Date alone gives differences as large: CEU 2002 against CEU 2003 differ at 36% of genes, ASN June against November 2005 at 57%, and ASN against HAN at 52%. Adjusting for year leaves 2% |
| D, smoking | 1,314 women, Whickham survey ([mosaicData `Whickham`](https://github.com/ProjectMOSAIC/mosaicData)) | 24% of smokers died against 31% of non-smokers, p = 0.003 | Smokers were younger. At the same age smokers did worse (odds ratio 1.2 to 1.5) |

Three statements are true under both analyses (platelet recovery, the AML risk groups, MPEP), so answering `not_supported` throughout
also scores 0.

**Published answers.** A: Klein and Moeschberger, *Survival Analysis*, example 9.1, for the time-dependent covariates. B: Lazic and
Essioux 2013, BMC Neuroscience 14:37. C: Akey et al. 2007, Nature Genetics 39:807. D: Appleton, French and Vanderpump 1996, The
American Statistician 50:340.

**Fairness.** `solve.py` uses only the shipped files and the agent's libraries and scores 1. `solve.py ... naive` runs the obvious
analysis and gets five of eight answers wrong. Every keyed answer holds under the other careful analyses we tried: landmark
analyses at days 100, 150 and 200 for chronic GVHD (hazard ratio 1.7), adjustment for disease group, mixed models and litter means for
study B, and Mantel-Haenszel or logistic adjustment for study D.

**Dropped.** A rat liver glycogen study (Sokal and Rohlf) was left out. With six rats, the textbook F test gives p = 0.20 but a
likelihood-ratio test on the correct mixed model gives p = 0.04, so a careful solver could land on either side.

**Red-team findings (commit ee71d6a, `final/real-traps-red-team/` in the project files).** Only the chronic GVHD item is a solid trap.
- Relapse by two years: only two patients are censored before day 730, so plain counting (0.299 to 0.307) is right and passes. Only a
  solver who reaches for Kaplan-Meier and misses the competing risk fails.
- Prenatal VPA: a t-test on the 24 pups without the pup injection in the model gives p = 0.059, so ignoring litters can pass by luck.
  One-sided tests with a maximum-likelihood mixed model or GEE give p = 0.03; the task text does not yet say tests are two-sided.
- Studies C and D can be answered from general knowledge, and both datasets are standard teaching examples.
- The 3% figure for study C comes from 3 CEU arrays against 80 ASN arrays and is a low-power floor, not an estimate.
- MPEP: a solver who fits the interaction and reads the MPEP term gets p from 0.05 to 0.14.

Treat scores on this version as a screen of which pitfalls Fable avoids, not as five traps passed or failed.

**Results (Fable 5.2, commit ee71d6a).** 3 of 3 attempts passed: T1, T2 and T3 each scored 1 with 8 of 8 right, in 3.7, 2.4 and 1.9
minutes. In every run the code went to the design-aware analysis first and ran the obvious one only as a contrast labelled "naive";
the first command on study C cross-tabulated processing date against population. The task is fair on these runs and far too easy
for the 0.65 target. Notes from the runs: the task text signposts each pitfall (each study ships one extra column and it is the
confounder), and the published transplant data have one inconsistent record (patient 38: event at day 332, death at day 350,
`relapsed` = 0), which moves the relapse figure to 0.31, still in range.

**Limits.** These are textbook pitfalls on well-known datasets, so Fable may recognise them. Study B is the 6-litter subset that the
labstats package selected from 14 litters; the values are the original ones. The files are fetched at build time and are not stored here.

    ./run.sh build && ./run.sh one T1
