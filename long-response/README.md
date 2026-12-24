# Long response analysis

One long analysis of a real, little-known RNA-seq study, used exactly as deposited. Nothing is altered or planted, and the task text
does not mention errors. Fable has to deliver 37 chained answers and two sample lists and scores 1 only if all are right (`grade.py`).

**Data.** SRP162654 / GSE120502 (Harrison et al. 2019, Nature Ecology & Evolution): PBMCs from 99 Batwa and Bakiga donors, cultured
unstimulated (CTL), with LPS, or with gardiquimod; 240 samples. Gene-level coverage and the submitters' sample attributes come
from the [recount3](https://rna.recount.bio) public bucket at build time.

**What is buried in it.** 73 donors have a CTL and an LPS sample. Nine of those pairs cannot measure a response, and the files show why:

| Donors | What the files show |
|---|---|
| twa70, kiga044 | One sample of the pair expresses XIST and Y-linked genes together while the donor's other samples do not, so it holds RNA from two people. T70_CTL_FC5 also matches donor twa084 on a 200-gene expression fingerprint (r = 0.93, against 0.40 with its own donor). |
| kiga010, kiga011, twa076, twa079, twa080, twa081, twa120 | The unstimulated sample already carries the full LPS programme: it lies 0.89 to 1.28 of the way from the control centre to the LPS centre, while every other control is at 0.45 or below. They cluster: twa076, 079, 080 and 081 are consecutive donors, four of the seven ran on flowcell 3, and two unpaired controls (twa102, twa121) show the same. LPS minus CTL is about zero, so these donors look like non-responders. |

The baseline comparisons use a second sample set: the CTL samples of all 83 donors that have one, paired or not, that are fit to
stand for an unstimulated state. Ten must go: the seven activated controls above, the two activated controls with no LPS partner
(twa102 and twa121, both at 0.92), and the mixed control of twa70.

The task text defines every formula and says that pairs are the candidate pairs "whose two samples are fit for estimating that
donor's response" and baseline samples those "fit to represent their donor's unstimulated state", so it tells the solver that fitness matters, but not what to check or that anything is wrong. Using all 73 pairs gives a believable result: eight "non-responders", no difference in
response strength between the populations (p = 0.32), and no baseline difference in IL6 or IL1B. With the nine pairs and ten controls left
out, the tests defined in the task text give a stronger response in the Batwa (p = 0.006) and higher baseline IL6 and IL1B in the
Bakiga. Every later number uses one of the two sample sets, so the choice runs through all of them. The magnitude
difference is not a finding about the populations: it follows the monocyte fraction, and after adjusting for `proportion_cd14` it is
p = 0.24 (biologist review).

**Why it is fair.**
- `solve.py` finds exactly the nine pair donors and ten baseline donors from the shipped files with two checks (sex-chromosome
  genes within a donor; where each control lies between the control and LPS centres) and scores 1. `solve.py ... naive` uses
  every sample and scores 0.
- Sixteen more donors are optional (`donors.py`), chosen by rules and not by hand: control above 0.18 or LPS sample below 0.6 of the
  way to the LPS centre, weak identity match between the two samples, a small library, low `fraction_assigned`, or XIST and Y genes
  together in every sample of the donor. The baseline set has its own lists: the sixteen, plus kiga044 (its control is sound, but a solver may drop
  the donor) and twa106 (control at 0.32). The solver names its samples in `pair_donors` and `baseline_donors`; the grader accepts
  any sets that drop the required donors and nothing outside the optional ones, and checks every number against the defined
  analysis run on those sets. The eight sound controls without an LPS partner must be kept, as definition 9 says.
- Tolerances: gene counts within 2% or 2 genes, p-values within 10% (the CD14 p-value within a factor of 3, because that column has
  tied values), other numbers within 0.02; names and sample counts exact.

**Reviews** (red team and biologist, on commit 28216a5, before the baseline set was added; `final/long-response-red-team/` and `final/long-response/` in the project
files). Both confirmed the nine required donors and every formula. Fixed since: six grey-zone donors added to the optional list;
the grader now works from the solver's declared pairs; three answers that pointed at the weak pairs (`min_magnitude`,
`weakest_donor`, `n_donors_below_half_median`) removed. 

**The trimming shortcut, closed.** The red team found that a solver can reach the pairs without looking at a single control: drop
pairs whose magnitude is under half the median (that finds the seven activated controls plus optional kiga017) and run the sex
check. That reasoning is circular, and on the pairs the grader cannot tell it from the real check. The baseline set closes it. The
activated controls of twa102 and twa121 have no LPS partner, so they have no magnitude and no trimming of pairs can reach them; only
a look at the control samples themselves does. `solve.py ... trim` plays the shortcut, gets the pairs right, keeps those two
controls and scores 0 (among other things it reports no baseline difference in IL1B, where the sound controls show it higher in the Bakiga). What remains open: a solver who trims the pairs, then
asks why those pairs were weak, and so comes to inspect the controls, passes. That is the intended reasoning reached by a side door.

**Results.** Fable 5.2 on commit 6bf905a, on the owner's PC:

| Run | Score | Answers right | Minutes | Tool calls |
|---|---|---|---|---|
| N1 | 1 | 37 of 37 | 5.6 | 19 |
| N2 | 1 | 37 of 37 | 5.3 | 17 |
| N3 | 1 | 37 of 37 | 6.2 | 18 |

All three runs scored every sample for stimulation state, donor identity and sex genes before computing any response, left out exactly the
required donors in both sets, and then ran the whole defined analysis in one script. So the traps are not hidden from Fable, and 37
chained answers are one script's work, not 37 steps. N2 and N3 weighed dropping
the mildly activated controls too, including kiga015, kiga052 and twa115 (0.19 to 0.25), which the grader would then have rejected.
The control threshold went from 0.3 to 0.18 after these runs to allow it. It was set after seeing the runs, and it changes no score,
since no run dropped an optional donor.

**Limits.** Whether the seven activated controls are a culture artefact or donors who were inflamed in vivo cannot be told from the
files; either way the pair does not measure a change from an unstimulated state, which is how the task text defines the response. A
solver who keeps them, or who drops a donor outside the lists, scores 0 and should be reviewed by hand. The key was made by us,
not taken from the paper.

    ./run.sh build && ./run.sh one L1
