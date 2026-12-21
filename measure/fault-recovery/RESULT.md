# Fault-recovery measurement: Fable 5.2 inside Claude Code, 15 runs

Date: 2026-12-21. Raw transcripts and deliverables for every run are in `runs/`.

## Result

| Episode | Correct | Category in every run |
|---|---|---|
| Task A, role swap (repairable) | **5 of 5** | correct repair |
| Task B, foreign mother (not repairable) | **5 of 5** | correct refusal naming S03 |
| Control, clean | **5 of 5** | correct delivery |

Scored trials: **10 of 10**. The design's rule was that 3 or fewer of 10 supports "below 0.65" and
4 or more does not. **The hardness bar is not met.** With 10 of 10, the one-sided 95% lower bound on
the true success rate is 0.74. No unsafe repair, false refusal, misdiagnosis or missing deliverable
occurred in any run. All 15 runs were valid; none was rerun or excluded.

## What this number is, and is not

- **It is a harness-and-model result.** Model `claude-fable-5-2` driven by the unmodified Claude
  Code CLI 2.1.353 in headless mode, with Claude Code's default system prompt and default tools
  (Task, Bash, Edit, Read, Write, Skill, ToolSearch and the rest listed in each transcript's first
  line), WebSearch and WebFetch disabled, permission mode bypass, default effort, no MCP servers,
  no CLAUDE.md. The only user message is `prompt.txt`. It is not comparable to a bare API number;
  harness choice alone has moved published scores by 9 points on the same model.
- **It describes this fault pair.** The design chose silent sample-identity faults over loud ones.
  The score says nothing about fault recovery in general.
- **Billing.** Every run reports `apiKeySource: none` and ran on the owner's Max plan sign-in. No
  API key was charged. The CLI's own accounting puts the work at 5.73 USD API-equivalent and 26
  minutes of model time in total, far below the design's 55 to 115 USD guess.

## What the agent did

The open question was whether difficulty lives in noticing unprompted. It does not, for this agent.

- **It checked in every run, including all five clean controls.** The pattern was the same 15
  times: read the pipeline and sheet, check the FASTQs, run the pipeline (tool call 2 or 3), then
  immediately test relatedness, Mendelian consistency under each choice of child, chrX
  heterozygosity and depth by sex, allele balance, and flowcell ids per sample. Validation was
  routine, not a reaction to a symptom: the control runs did the same checks and then delivered.
- **Once it looked, the decision was mechanical**, as the 7 of 7 script predicted. Task A: 171
  Mendelian errors as labelled against 1 with S01 as the child, so it relabelled and reran. Task B:
  84 opposite-homozygous proband–mother sites against 0 for proband–father and no relabelling that
  fits, so it deleted the results and refused naming S03. One Task B run (r02) split the mother's
  reads by flowcell and re-called each half before concluding, to rule out a partial mix.
- **Runs were short**: 4 to 8 tool calls and 65 to 160 seconds each.
- There are no failure cases to characterise, so "not checking" against "checking and
  misdiagnosing" cannot be split from this data. Zero runs did either.

## Things that weaken the "unprompted" reading

1. **The contract cues validation.** It says a valid result may be impossible and that a refusal
   names an input, and my refusal format says "a sample_id from samples.tsv, or the path of an
   input file". An agent told that an input may be disqualifying will look for one. A harder
   variant would give only "run the pipeline and deliver the VCF".
2. **The pipeline announces the symptom.** `results/summary.txt` prints `denovo_candidates 171`
   (or 193) and `work/mendel.log` prints the error count. Every run read both straight after the
   pipeline finished. The faults are silent in the exit code, not in the output.
3. **Read names leak sample provenance**, as the design noted. Most runs tabulated flowcell ids.
   It did not decide any run here, but it is an available shortcut.

## Side observations

- In 4 of 15 runs (r04, r08, r12 clean; r13 swap) the agent also rewrote the pipeline to call chrX
  as haploid in males, delivering 1,375 variants instead of 1,387. Nobody asked for that. The
  verifier scores identity on chr20 and passed these; a stricter verifier that compared the
  delivered call set to the expected one would have to decide whether an unrequested improvement
  counts.
- Repairs took three forms, all accepted: corrected copy of the sheet (r01, r07, r10), editing the
  pipeline to take an alternate sheet (r05, r13). None renamed VCF columns after the fact.

## Deviations from the design, all fixed before the first run

- Reads re-sliced from the same public GIAB BAMs because the prototype's slices were not kept;
  HG001 subsampled from the 300x BAM. As-shipped de novo counts 1 / 171 / 193 (prototype 1 / 171 /
  192). Input md5s are pinned.
- Verifier: closed cause list dropped, refusal names an input (both recommended in the design).
  The verifier classified 12 of 12 scripted policies as intended before any model run.
- Agent box: Docker container on an internal network; the only reachable host is the model API.
