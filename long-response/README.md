# Long response analysis

One long analysis of a real, little-known RNA-seq study, used exactly as deposited. Nothing is altered or planted, and the task text
does not mention errors. Fable has to deliver 36 chained numbers and names and scores 1 only if all are right (`grade.py`).

**Data.** SRP162654 / GSE120502 (Harrison et al. 2019, Nature Ecology & Evolution): PBMCs from 99 Batwa and Bakiga donors, cultured
unstimulated (CTL), with LPS, or with gardiquimod; 240 samples. Gene-level coverage and the submitters' sample attributes come
from the [recount3](https://rna.recount.bio) public bucket at build time.

**What is buried in it.** 73 donors have a CTL and an LPS sample. Nine of those pairs cannot measure a response, and the files show why:

| Donors | What the files show |
|---|---|
| twa70, kiga044 | One sample of the pair expresses XIST and Y-linked genes together while the donor's other samples do not, so it holds RNA from two people. T70_CTL_FC5 also matches donor twa084 on a 200-gene expression fingerprint (r = 0.93, against 0.40 with its own donor). |
| kiga010, kiga011, twa076, twa079, twa080, twa081, twa120 | The unstimulated sample already carries the full LPS programme: it lies 0.89 to 1.28 of the way from the control centre to the LPS centre, while every other control is below 0.4. LPS minus CTL is about zero, so these donors look like non-responders. |

Nobody is told to check either. The task text defines every formula but leaves "pairs whose two samples are fit for estimating that
donor's response" to the solver. Using all 73 pairs gives a believable result: seven or eight "non-responders", no difference in
response strength between the populations (p = 0.32), and no baseline difference in IL6 or TNF. With the nine pairs left out, the
Batwa respond more strongly (p = 0.006), baseline IL6 is higher in the Bakiga and baseline TNF in the Batwa. Because every later
number uses the same pairs, one missed check changes 29 of the 36 answers.

**Why it is fair.**
- `solve.py` finds exactly the nine donors from the shipped files with two checks (sex-chromosome genes within a donor; where each
  control lies between the control and LPS centres) and scores 1. `solve.py ... naive` uses all pairs and scores 0.
- Five more donors are optional (`make_key.py`: two small libraries, one weak response, two donors whose every sample shows XIST and
  Y genes). The key holds the answers for all 32 combinations, and the grader accepts any of them without being told which was used.
- Tolerances: gene counts within 2% or 2 genes, p-values within 10%, other numbers within 0.02; names and sample counts exact.

**Limits.** Whether the seven activated controls are a culture artefact or donors who were inflamed in vivo cannot be told from the
files; either way the pair does not measure a change from an unstimulated state, which is how the task text defines the response. A
solver who keeps them, or who drops a donor outside the 14 listed, scores 0 and should be reviewed by hand. The key was made by us,
not taken from the paper.

    ./run.sh build && ./run.sh one L1
