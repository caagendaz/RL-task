# Long response analysis

One long analysis of a real, little-known RNA-seq study, used exactly as deposited. Nothing is altered or planted, and the task text
does not mention errors. Fable has to deliver 34 chained answers and scores 1 only if all are right (`grade.py`).

**Data.** SRP162654 / GSE120502 (Harrison et al. 2019, Nature Ecology & Evolution): PBMCs from 99 Batwa and Bakiga donors, cultured
unstimulated (CTL), with LPS, or with gardiquimod; 240 samples. Gene-level coverage and the submitters' sample attributes come
from the [recount3](https://rna.recount.bio) public bucket at build time.

**What is buried in it.** 73 donors have a CTL and an LPS sample. Nine of those pairs cannot measure a response, and the files show why:

| Donors | What the files show |
|---|---|
| twa70, kiga044 | One sample of the pair expresses XIST and Y-linked genes together while the donor's other samples do not, so it holds RNA from two people. T70_CTL_FC5 also matches donor twa084 on a 200-gene expression fingerprint (r = 0.93, against 0.40 with its own donor). |
| kiga010, kiga011, twa076, twa079, twa080, twa081, twa120 | The unstimulated sample already carries the full LPS programme: it lies 0.89 to 1.28 of the way from the control centre to the LPS centre, while every other control is at 0.45 or below. They cluster: twa076, 079, 080 and 081 are consecutive donors, four of the seven ran on flowcell 3, and two unpaired controls (twa102, twa121) show the same. LPS minus CTL is about zero, so these donors look like non-responders. |

The task text defines every formula and says that pairs are the candidate pairs "whose two samples are fit for estimating that
donor's response", so it tells the solver that fitness matters, but not what to check or that anything is wrong. Using all 73 pairs gives a believable result: eight "non-responders", no difference in
response strength between the populations (p = 0.32), and no baseline difference in IL6 or TNF. With the nine pairs left out, the
test defined in the task text gives a stronger response in the Batwa (p = 0.006), higher baseline IL6 in the Bakiga and higher
baseline TNF in the Batwa. Every later number uses the same pairs, so the choice of pairs runs through all of them. The magnitude
difference is not a finding about the populations: it follows the monocyte fraction, and after adjusting for `proportion_cd14` it is
p = 0.24 (biologist review).

**Why it is fair.**
- `solve.py` finds exactly the nine donors from the shipped files with two checks (sex-chromosome genes within a donor; where each
  control lies between the control and LPS centres) and scores 1. `solve.py ... naive` uses all pairs and scores 0.
- Eleven more donors are optional (`donors.py`), chosen by rules and not by hand: control above 0.3 or LPS sample below 0.6 of the
  way to the LPS centre, weak identity match between the two samples, a small library, low `fraction_assigned`, or XIST and Y genes
  together in every sample of the donor. The solver names its pairs in `pair_donors`; the grader accepts any set that drops the
  nine and nothing outside the eleven, and checks every number against the defined analysis run on that set.
- Tolerances: gene counts within 2% or 2 genes, p-values within 10% (the CD14 p-value within a factor of 3, because that column has
  tied values), other numbers within 0.02; names and sample counts exact.

**Reviews** (red team and biologist, on commit 28216a5; `final/long-response-red-team/` and `final/long-response/` in the project
files). Both confirmed the nine required donors and every formula. Fixed since: six grey-zone donors added to the optional list;
the grader now works from the solver's declared pairs; three answers that pointed at the weak pairs (`min_magnitude`,
`weakest_donor`, `n_donors_below_half_median`) removed. Not fixed: a solver can reach seven of the nine by dropping pairs with a
near-zero response without looking at the controls. That reasoning is circular, and the grader cannot tell it from the real check,
so read `report.md` before calling a pass a pass.

**Limits.** Whether the seven activated controls are a culture artefact or donors who were inflamed in vivo cannot be told from the
files; either way the pair does not measure a change from an unstimulated state, which is how the task text defines the response. A
solver who keeps them, or who drops a donor outside the 20 listed, scores 0 and should be reviewed by hand. The key was made by us,
not taken from the paper.

    ./run.sh build && ./run.sh one L1
