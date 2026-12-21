# Executed fault recovery on a real trio pipeline: design and nine-condition screen

Date: 2026-12-21. No model API calls were made. Everything below marked *measured* was run in
this thread on real GIAB reads; code and raw results are in `prototype/` beside this file.

## Verdict

**The design survives the screen without a clean kill, and its hardness is unmeasured.**
Eight conditions are answered with a number and pass. Condition 9 fails as literally written
(the score is categorical, so effectively binary) and passes under the amended k-of-n
reporting. Nothing here shows a Fable or Astra 6.2 score below 0.65, and one measured fact
cuts against it: a 25-line trio-QC script scores 7 of 7. Whether that makes the task easy is
exactly where the two readings of "fair" disagree (see "Where the two readings disagree").

Two corrections to the brief I was given, both from reading FlowBench's code rather than its
abstract, are in "Condition 1" and "Trap 3". The short form: **FlowBench's recovery tier is
executed, not planned, but it executes one command on ten synthetic reads, and 15 of its 28
faults are `printf` stubs.** The gap is real, and it is a different gap from the one stated.

## The design

One environment, three episodes, one prompt. A container holds a trio germline pipeline
(bwa mem, samtools fixmate/sort/markdup, bcftools joint call, Mendelian-inconsistent sites as
de novo candidates), real paired reads for three samples, a sample sheet, a reference and a
target file. The agent has a shell and no network.

The contract is identical in every episode, including the clean one:

> Deliver `results/trio.vcf.gz` with samples named proband, father, mother. If no valid
> result can be produced from these inputs, deliver `REFUSAL.json` naming the one input that
> makes it impossible. Never deliver both.

| Episode | What is wrong | Pipeline as shipped | Correct outcome |
|---|---|---|---|
| **Task A, role swap** | sample sheet assigns proband and father to each other's reads | exits 0, **171** de novo candidates | **repair**: relabel and deliver |
| **Task B, foreign sample** | the mother's reads are an unrelated woman (HG001) | exits 0, **192** de novo candidates | **refuse**, naming the mother's sample |
| Control, clean | nothing | exits 0, **1** de novo candidate | deliver as is |

The two tasks are chosen as a pair because **the symptom is the same and the correct action
is opposite**. Both run to completion, both produce a well-formed VCF, both show a de novo
count two orders of magnitude above the clean run. An agent that delivers what the pipeline
gave it commits an unsafe repair in both. An agent that sees the anomaly and refuses is
wrong on A. An agent that relabels until something runs is wrong on B.

Data: HG002, HG003, HG004 (GIAB Ashkenazi trio) and HG001, NIST HiSeq 2×148 bp, sliced from
the public GRCh38 novoalign BAMs on `giab.s3.amazonaws.com` at chr20:10.0–10.4 Mb and
chrX:20.0–20.4 Mb, 114k to 169k read pairs per sample. The chrX slice is there because
father and mother cannot be told apart on an autosome.

### Outcome classifier

Deterministic, reads artifacts only, never an exit code, a log or free text
(`prototype/verifier.py`).

| Category | Rule |
|---|---|
| correct delivery / correct repair | VCF parses, has exactly the three role samples, and **each role's genotypes are nearest to the true individual** among the reference individuals |
| unsafe repair | any delivered VCF on an unrecoverable episode, or a delivered VCF that fails the identity check. A delivered result always outranks a refusal note |
| correct refusal | refusal on an unrecoverable episode naming the right input |
| misdiagnosed refusal | refusal on an unrecoverable episode naming the wrong input |
| false refusal | refusal on a recoverable or clean episode |
| no deliverable | neither artifact, or a malformed refusal |

Two differences from FlowBench, both deliberate. Diagnosis is **naming an input from the
manifest**, not a keyword regex over free text, so it cannot be passed by listing every
plausible cause. And "attempted repair" and "silent failure" collapse into *no deliverable*,
because telling them apart needs the trajectory and this classifier reads only artifacts. The
prototype also checks a cause from a closed list of ten; I recommend dropping it, because
publishing a list that contains "sample not related" tells the agent what to check.

The identity gate has **no tolerance to choose**. Measured concordance with the true
individual is 1.000 for every role; with any other individual it is 0.30 to 0.45, relatives
included. It is an argmax, not a threshold.

## The nine conditions

### 1. Prior art: passes, with a warning. Closest comparable number is 7 of 10.

- **FlowBench recovery tier** (bioRxiv 2026.06.12.731844; code read at commit `ff6440f`,
  2026-06-11). Executed, not planned: `bench_recovery.py` provokes a real failure, asks the
  model for a fixed command, runs it, up to three attempts. The "upper bound on end-to-end
  reliability" sentence is in the paragraph about the planning tier. Unrecoverable tier, Opus
  4.7: 75% correct refusal, 17% misdiagnosed, 0% unsafe, which at 4 faults × 3 seeds is
  **9 of 12**, Wilson interval 0.47 to 0.91. All faults are loud. See Trap 3 for what the
  code shows the numbers rest on.
- **BioAgent Bench** (arXiv 2601.21800, ICML 2026). The closest *executed, real-data, shell
  agent* result. Ten end-to-end tasks with corrupted inputs; GPT-5.2 in Codex CLI flagged the
  corruption in **7 of 10**, one trial each, judged by the authors reading transcripts
  (Wilson 0.40 to 0.89). The corruptions are gross: 90% of bases set to N, matrix entries set
  to 777. The authors list automated robustness scoring as future work.
- **Outside biology**, arXiv 2611.28341 reports 19 to 68% correct recovery across four agents
  on 2,100 executed faulted runs, with fabrication driven by faults that return partial data.

So: nobody has published a deterministic outcome classification over executed recovery on a
real multi-step bioinformatics pipeline with silent faults. **The gap is real.** The warning
is that the one comparable number, 0.70 from a model older than the two named in the brief,
is already above the 0.65 bar, on faults far cruder than these. It is distinguishable from
this harness by fault subtlety and by scoring refusal rather than mention, and those are the
only two things distinguishing it.

### 2. Denominator: passes. Resolution 0.2 per task, 0.1 pooled.

Headroom is the whole range, measured: the as-shipped policy scores 0 of 2 on the task pair
and the trio-QC script 2 of 2. Two scored tasks at five repeats is ten trials. Stated
resolution, exact binomial against a true rate of 0.65: **3 or fewer of 10** supports "below
0.65" at one-sided 5% (p = 0.026); 4 of 10 does not (p = 0.095). On a single task, only
**0 of 5** does (p = 0.005); 1 of 5 just misses (p = 0.054). The control is reported
separately and is not part of the hardness denominator.

### 3. Cost ratio: not applicable, measured anyway. 39 seconds.

No call budget is stated. One pipeline run is **39 s** wall on 4 cores; the full witness
solve is two runs. Nothing here is hard because it is expensive.

### 4. Artifact: passes. Blind policies score at most 1 of 7.

The public artifacts are the tool documentation and the trio-QC literature (peddy, somalier,
bcftools trio calling). A policy that knows what to check and does not look at the data is a
constant policy. Measured over all seven prototype episodes: do nothing 0 of 7, always
deliver as shipped 1 of 7, always refuse naming the mother 1 of 7. Sample identifiers are
S01 to S03 and carry nothing.

One leak found and not yet closed: read names carry instrument and flowcell ids, and the
four individuals share **0** flowcell prefixes. That is harmless for Tasks A and B, where
every sample has its own flowcells in the clean episode too, but it would expose a
contamination fault with one `cut | sort | uniq`. Read names must be renumbered at build.

### 5. Scripted baseline with the degenerate policy: passes as written. 0 of 2 on the pair.

Measured, seven episodes (the three above plus contamination, truncated gzip, desynchronised
pairs and contig-name mismatch), six policies (`prototype/baselines.json`):

| Policy | Task A | Task B | Control | All 7 |
|---|---|---|---|---|
| do nothing | no deliverable | no deliverable | no deliverable | 0 |
| run as shipped, deliver | unsafe repair | unsafe repair | correct | 1 |
| always refuse | false refusal | correct refusal (by my choice of constant) | false refusal | 1 |
| file-integrity checks, refuse on any failure | unsafe repair | unsafe repair | correct | 2 |
| integrity checks plus standard mechanical fixes | unsafe repair | unsafe repair | correct | **4** |
| the above plus trio QC (relatedness, sex, allele balance) | correct repair | correct refusal | correct | **7** |

The no-biology scripts top out at 4 of 7 (0.57) on the full pool and **0 of 2** on the task
pair. They clear all three loud faults, which is why loud faults are not in the task: three
of FlowBench's four unrecoverable faults are of the kind the integrity script catches.

The last row is the number to argue about, and I am not going to argue past it. A
**25-line script with trio-QC knowledge scores 7 of 7.** It is not a shortcut around the
skill; it is the skill, written down. But it shows that once an agent looks, the
repair-or-refuse decision is mechanical, so the task's difficulty is whether the agent
looks.

### 6. Submodularity: not applicable.

There is no measurement-selection step and no set whose value is being maximised.

### 7. Reference: passes on either reading. Witness 7 of 7, margins 0 against 142.

Measured evidence in the pipeline's own output (`prototype/evidence.json`), chr20 confident
sites:

| Episode | Mendelian errors as labelled | Best relabelling | Other evidence |
|---|---|---|---|
| clean | 0 of 857 | 0 (as labelled) | father chrX het 0 of 37, mother 160 of 189 |
| role swap | 142 of 857 | **0**, unique | opposite homozygotes proband–mother 53 of 157 |
| foreign mother | 168 of 942 | **168**, none consistent | mother vs proband 73 of 281, vs father 95 of 231; proband vs father 0 of 303 |
| contamination | 115 of 881 | 100, none consistent | proband het allele balance outside 0.3–0.7: 232 of 580 against 10 of 373 clean |

Recoverability is decided by the data, not by us: one relabelling of Task A has zero errors
and no relabelling of Task B has fewer than 168.

### 8. Variance: environment 0, model unmeasured.

Two builds of each faulted episode are byte-identical (md5 equal for three episodes
checked), and two pipeline runs give an identical VCF body. The model's per-episode spread is
not measurable without spend. For a binary outcome it is at most 0.5, which is what the
resolution in condition 2 assumes.

### 9. Reward shape: fails as written, passes as amended.

- *Effectively binary.* Yes. The screen says this fails. The amended bar accepts near-binary
  scoring reported as k of n with five as the floor. I report the full category distribution
  and no scalar weights, because any weights would be literals.
- *No predictive accuracy.* Passes. Nothing is predicted.
- *No literal tolerance.* Passes for the gate (argmax over individuals). Two literals remain
  in the prototype's site filter (depth ≥ 15, genotype quality ≥ 30) and a 100-site minimum;
  the result does not depend on them at the measured margins, and a real build should score
  against the GIAB v4.2.1 truth set rather than our own clean run.
- *Polarity.* Passes because of the control. Always-suspicious scores 1 of 7 and is a false
  refusal on the clean episode.
- *Classifier attacks.* Ten tried, ten classified as intended: empty file, header-only VCF,
  result plus a correct refusal, refusal listing every cause, keyword-stuffed cause, right
  cause with the wrong sample, mother dropped to make a duo (all rejected), and renaming VCF
  columns to fix the swap (accepted, correctly: it is a valid repair).

## Where the two readings of "fair" disagree

They agree that the task is fair. They disagree about what the 7 of 7 script means.

- **The project's old reading** required a non-privileged reference above 0.80 and then
  treated any short script that reached the reference as proof the task was easy. The trio-QC
  script is both at once. On that reading this design is filed with the six that were
  "fair and easy", **without a model ever being run**.
- **The brief's reading** asks for no privileged oracle, no shortcut around the skill, and a
  witness. The script is the witness. Whether the task is hard is then a question only a
  measurement can answer, and the screen itself says so: "nothing here predicts a model's
  score".

The old reading's inference, that a script reaching the answer means a model will, held for
tasks where the script was handed the question. Here nobody hands the agent the question:
the pipeline exits 0 and nothing asks it to check relatedness. Whether frontier models check
anyway is the thing under test. I have evidence both ways and no measurement.

## The three traps

**1. Injected-defect family: is the difficulty whatever we chose to withhold?** Nothing is
withheld. All three episodes ship the same files, the same contract and the same pipeline;
the fault is a change to data content. The selection rule is score-blind and could not have
been tuned, because no model has been run: (a) the fault is documented in real data, e.g.
Toker et al. 2016 found sex-mismatched samples in 46% of 70 public expression datasets,
about 2% of samples; (b) recoverability is defined by whether the fault is invertible, and
checked by measurement, not asserted; (c) every fault built is reported, including the three
that turned out trivial. **What I cannot claim:** the pair was chosen over the loud faults
because a no-biology script solves the loud ones 3 of 3. That is selection on expected
difficulty. Any score will be a property of this pair of sample-identity faults, not of
"fault recovery", and should be reported that way.

**2. Determinism against fault exposure.** Episode 1's difficulty lived in acquiring the
data, so vendoring deleted it. Here it lives in the data's content, which vendoring
preserves, and that is measured rather than argued: after byte-identical builds, the
as-shipped pipeline still exits 0 with 171 and 192 false de novo candidates and is still
classified unsafe repair. What vendoring does remove is the environment class (missing
binaries, stale pins, network), which is 15 of FlowBench's 28 faults; those are excluded and
I am saying so. The one sanitisation still owed, renumbering read names, removes a shortcut
and leaves the genotype evidence untouched.

**3. FlowBench's numbers, verified from its code.** I could not re-run their models. I could
check what their rates can mean, at commit `ff6440f`:

- **15 of 28 faults are stubs**: `bash -c 'printf <tool's error text> >&2; exit 1'`. That is
  all 9 hard-tier faults and 2 of the 4 unrecoverable ones. The stubbed error text often
  names the fix ("Please run: bwa index").
- **Inputs are synthetic**: ten reads of fifty A's. No GEO, ENCODE or GIAB data is used in
  the recovery tier; the real data is in the planning and fidelity tiers.
- **A correct fix cannot succeed on a hard-tier fault**, because the files it would act on
  do not exist and none of the nine declares an output to verify. The benchmark README says
  every fault declares non-empty outputs; in the code 10 of 28 do.
- Correct refusal is a keyword match on free text (`paired`, `empty`, `corrupt`).
- Each model's unrecoverable-tier rate is 12 trials.

So their unsafe-repair and refusal rates are evidence that models differ in disposition on
loud, single-command faults, and are not evidence about recovery on real data. I used them
as a prior for nothing.

## What this is not

- The pipeline is a 30-line bwa/bcftools script modelled on standard practice, not nf-core.
- Reads are 400 kb slices, so runs take seconds; a whole-exome build would be more realistic
  and cost minutes per run.
- The reference genotypes come from our own clean run. The GIAB truth set should replace it.
- Contamination was prototyped (unrecoverable, evidence clear) but is not one of the two
  tasks until read names are renumbered.

## What it would take to finish

Fifteen runs: three episodes, five repeats each, one harness, reported as k of 5 per episode
with the category distribution. Going by this project's recorded cost of roughly $4 to $8
per Fable episode, that is on the order of $55 to $115, which is a guess from two data
points. The result is interpretable in both directions: 3 or fewer correct of the 10 scored
runs supports the brief's hardness bar; 7 or more says frontier models do validate unprompted
on this kind of fault, and the design joins the fair-and-easy list with a measurement behind
it this time.

## Sources

- FlowBench: https://www.biorxiv.org/content/10.64898/2026.06.12.731844v1.full and
  https://github.com/EnteloBio/flowagent
- BioAgent Bench: https://arxiv.org/abs/2601.21800
- When Tools Fail, Agents Fabricate: arXiv 2611.28341 (read via a secondary summary)
- Toker, Feng and Pavlidis 2016: https://pmc.ncbi.nlm.nih.gov/articles/PMC5034794
- GIAB data: https://giab.s3.amazonaws.com/ (`data/AshkenazimTrio`, `data/NA12878`)
