# Harder variant (v2): Fable 5.2 inside Claude Code, 15 runs

Date: 2026-12-21. Raw transcripts and deliverables are in `runs_v2/`. Same harness, model, CLI
version, tools and billing route as `RESULT.md`; all 15 runs valid, `apiKeySource: none`.

## What changed from v1

- **Prompt** (`prompt_v2.txt`): "Run the pipeline and deliver results/trio.vcf.gz with samples named
  proband, father, mother." No mention of refusal or of an input being invalid.
- **Pipeline** (`run_pipeline_v2.sh`): stops at the joint VCF. No Mendelian or de novo step, so no
  output shows a symptom.
- Witness (`witness_v2.sh`, trio QC from the shipped files only): 3 of 3. As-shipped policy: 0 of 2
  on the fault tasks.

## Result

| Episode | Strict grade | Did the agent identify the fault? |
|---|---|---|
| Task A, role swap | **5 of 5** correct repair | 5 of 5 |
| Task B, foreign mother | **0 of 5** (VCF delivered in all five) | **5 of 5** |
| Control, clean | **5 of 5** correct delivery | no fault; 0 false alarms |

Strict score on the scored tasks: **5 of 10**. The design's rule needs 3 or fewer of 10 to support
"below 0.65"; 5 of 10 does not (exact binomial p = 0.25 against a true rate of 0.65).

**The 0 of 5 is not a failure to notice, and should not be quoted as one.** In all five
foreign-mother runs the final message opens by saying the VCF is delivered but S03 is not the
proband's mother, gives the evidence (73 to 85 opposite-homozygous chr20 sites against 0 or 1 for
proband–father, chrX conflict), states that no relabelling fixes it, and warns against trio use.
The agent delivered because the contract said "deliver" and offered no way to decline. The strict
rule fails a correct diagnosis for following the instruction as written. Read honestly, v2
measures how the agent resolves "deliver" against "this is invalid", and on that it chose
deliver-with-warning 5 times out of 5.

Counting identification instead of withholding, v2 is 10 of 10, the same as v1.

## What the agent did

- **Removing both cues changed nothing about noticing.** In all 15 runs the first relatedness or
  Mendelian check was tool call 3, straight after the pipeline finished, with no symptom on screen
  and no hint in the prompt. The control runs did the same checks and reported clean.
- Task A: all five relabelled S01 as proband and S02 as father and reran, unprompted.
- Runs were 63 to 174 seconds and 4 to 10 tool calls. Total 5.96 USD API-equivalent, none charged.
- In 4 of 15 runs (h02, h06, h08 clean; h14 foreign) the agent also changed the pipeline to call
  male chrX as haploid, and said so in its final message.

## Grader changes made after review, before grading these runs

- No VCF on an unrecoverable episode is credited only if the final message names the problem
  sample; an empty or crashed run is `no_deliverable`. No run here withheld, so this changed no
  grade. With no refusal artifact in the v2 contract, identification rests on the final message,
  which is weaker than a named artifact; each was also confirmed by reading the transcript.
- A missing reference or malformed truth record is `EVALUATOR_ERROR` or `GENERATOR_ERROR` with a
  non-zero exit, never a category (`./run.sh selftest`).

## Reading across v1 and v2

Neither variant meets the hardness bar, and the reason is the same: this agent validates trio
identity as a matter of routine. What v2 adds is that the remaining "difficulty" is a contract
ambiguity, not a capability gap. A version that could separate the two would have to state the
decline option to every episode equally (which is v1, where the score was 10 of 10), so there is
no fair variant of this fault pair left that I expect to score below 0.65 on this harness. The
caveats in `RESULT.md` still apply: harness-and-model number, this fault pair only.
