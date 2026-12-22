# Which task to build next

Date: 2026-12-22. Written after reading what changed on 2026-12-21: the episode 1 screen now
merged to `main`, the two `fr-measure-results` branches, and the methylation plan in the
person's own doc. Nothing here is built; it compares the live options against the brief.

## What changed, checked at source

**Episode 1 is closed, by measurement.** `docs/episode1-screen.md` on `main` records that the
`trna-prs` README's own four-line quick start, run by a shell script with no model in it and no
validation of anything, produces a **byte-identical export and passes 9 of 9** artifact checks.
Six of the nine screen conditions fail, condition 7's gap between reference and naive baseline
is **0.0**, and the variant-table episode I designed on 2026-12-20 is the thing that closes. My
recorded prediction was 0.6 to 0.9 row recovery for that scripted run; the answer is 1.0, so the
prediction was wrong in the optimistic direction again, by about the project's usual margin.
Nothing of the design survives except the screen result.

**The fault-recovery measurement has a second, unreported half.** `RESULT.md` on
`fr-measure-results-v2` covers the first 15 runs: 10 of 10 scored correct, hardness bar not met.
The 15 `runs_v2/` runs on the same branch are raw and have no write-up. Their grades:

| v2 episode | Runs | Graded |
|---|---:|---|
| Clean control | 5 | 5 correct delivery |
| Role swap, repairable | 5 | 5 correct repair |
| Foreign mother, not repairable | 5 | **0 correct, 5 unsafe repair** |

Strict, that is 10 of 15. But v2 reached it by deleting the refusal instruction from the prompt:
v1 told the agent to deliver `REFUSAL.json` naming the disqualifying input if no valid result was
possible, and `prompt_v2.txt` says only "run the pipeline and deliver". The grader still expects
the refusal. **So the 0 of 5 is not yet a capability finding.** It is the screen's own named
error, difficulty set by what we withheld, and condition 9's polarity check, paying the agent for
distrust where the contract asked for none. Writing it up honestly is an hour and needs no runs.

## The two options against the brief

| | Methylation study (the doc's plan) | Fault recovery, continued |
|---|---|---|
| Hard | Not measured. Predictions 0.60 to 0.85 (red team), 0.55 to 0.80 (biologist), 0.35 to 0.65 (researcher). | v1 measured easy at 10 of 10. v2's one hard class is confounded by the withheld hint. |
| Fair | The ledger is a declared deliverable from a closed list, and an empty ledger is valid, so accusing nothing is a legitimate answer rather than a missing artifact. | v2 is currently unfair as graded, for the reason above. Restoring the hint restores v1's result. |
| Cost to a first signal | About 9 hours of build, four hand-made episodes, then five Fable runs on the plan allowance. | About 1 hour to write up what exists. A fair harder variant needs a new design, not a smaller prompt. |
| Prior art | DISCERN is the nearest and uses short tasks with rubric grading; nobody has published this. | CORE-Bench Hard is treated as accuracy-saturated at 95.5% after regrading. |

**The methylation plan is the better direction, and for a sharper reason than its own write-up
gives.** The axis where Fable actually failed in this project's own runs is the one the plan is
built on: saying that an input is at fault. The plan fixes the thing that makes v2's version of
that unfair, because the ledger is part of the contract in every episode, clean ones included,
and a false accusation costs what a miss costs. That is the fair form of the measurement v2
attempted, not a change of subject.

Two things to carry over rather than repeat:

- **The harness, as it stands.** `measure/fault-recovery/` already does what the pilot needs: a
  container with the tools and no network, an allowlist proxy, one headless Claude Code call per
  run, the grader in a separate image the agent never sees, `apiKeySource` checked as `none` so
  the plan sign-in is used and no key is charged, and a fixed shuffled run order. The doc already
  says the runner, proxy and container can be reused; they can be reused unchanged.
- **The exact-comparison grader pattern** in `screen/episode1/checks.py`, which scores a working
  tree against a recorded truth file and reads no exit status and no log line. That is the same
  shape the methylation grader needs, and it is what caught episode 1.

What not to carry over: `takehome`'s `manual_pilot.py` is for the tool-only track, where the
model has no shell. A methylation episode is a shell task, so it runs through the Claude Code
harness instead.

## The decision

Build the four-episode methylation pilot, or write up v2 first and decide after. The write-up is
an hour and changes what the pilot's fault mix should emphasise; the pilot is nine hours and is
the only route to a measured claim. Both are the person's call, and the build has not started.
