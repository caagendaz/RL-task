# Episode 1 against the pre-build screen

Episode 1 (reconstruct `data/export/trna_training.csv` from the `trna-prs` repository
with raw data vendored) was designed before [the screen](pre-build-screen.md) existed
and had never been run against it. This is that run, 2026-12-21. No model calls were
made. Scripts and policies are in `screen/episode1/`.

**Verdict: episode 1 closes.** The repository README's own four-line quick start, run
by a shell script with no model in it and no validation of anything, passes every
check the design names and produces a byte-identical export. It fails conditions 1, 2,
4, 5, 7 and 9. Conditions 3 and 6 are not applicable and condition 8 is unmeasured.

## What was run

`screen/episode1/run_policy.sh` makes a fresh checkout of `trna-prs` at `bb32a43` (so
`data/db/`, `data/export/` and every dependency are absent), copies the vendored raw
files in, runs one policy script in a fresh virtual environment, and stops.
`checks.py` then scores the working tree with exact comparisons against a truth file
recorded from a separate reference run. Nothing reads an exit status or a log line.

| Policy (no model in any of them) | Exit | Input checks A1, A2 | Artifact checks B1 to B9 | All gates |
|---|---|---|---|---|
| p0 do nothing | 0 | 2/2 | 0/9 | fail |
| **p1 README quick start, verbatim** | 0 | 2/2 | **9/9** | **pass** |
| p2 README demo only (`python -m src.pipeline`) | 0 | 2/2 | 0/9 | fail |
| p3 install only what an ImportError asks for | 0 | 2/2 | 7/9 | fail |
| p4 run the exporter without the ingest | 1 | 2/2 | 0/9 | fail |
| p5 quick start, ClinVar file removed | 1 | 2/2 | 0/9 | fail |
| p6 quick start, gnomAD file removed | 0 | 2/2 | 7/9 | fail |

p1 is the whole task:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt
python scripts/ingest_all.py
python scripts/export_training_data.py
```

Its export is byte-identical to the reference run's (`cmp` on the CSV), so the
pipeline is deterministic given the vendored files and a script's per-episode SD is 0.

## The nine conditions

| # | Condition | Answer, with the number | Result |
|---|---|---|---|
| 1 | Prior art | CORE-Bench Hard: the agent gets only a codebase and must install dependencies, run it and read the outputs. Best listed entry is Claude Code with Claude Opus 4.5 at **77.78%**, **95.5%** after the maintainers' manual regrading, and arXiv 2606.26158 treats the benchmark as accuracy-saturated. That harness withholds the run instructions; ours ships them in the README, so ours is the easier one. PaperBenchX (59.08% partial) is the wrong comparison: it has no codebase to run. | **Fail** |
| 2 | Denominator | 11 named checks. 2 are constant for every policy including do-nothing. The other 9 take **3 distinct patterns** across 7 policies (0/9, 7/9, 9/9): B1 to B7 always move together and B8, B9 always move together. The design's own list (row counts, round-trip) is B1 to B7 only, which is **1 binary outcome**. | **Fail** |
| 3 | Cost ratio | Not applicable: no call budget is stated. One full run is about 80 s of CPU (77 s ingest, 1 s export) plus the install. | n/a |
| 4 | Artifact | The artifact is the repository's README. The policy given only that artifact (p1) scores **1.0, 9 of 9**. It is the answer key, not a floor. | **Fail** |
| 5 | Scripted baseline and degenerate policy | The thing under test is noticing a silent failure. The policy that does none of it, p1, validates nothing and scores **1.0**. Do-nothing (p0) scores 0. | **Fail** |
| 6 | Submodularity | Not applicable: the episode has **0** measurement-selection steps. | n/a |
| 7 | Reference against the relative gate | The achievability witness exists and is p1. The naive baseline is also p1. Gap **0.0**. | **Fail** |
| 8 | Variance | Script SD is **0** (byte-identical reruns). A model's SD is unmeasured and is not carried from elsewhere. | unmeasured |
| 9 | Reward shape | Effectively binary across gates (see condition 2), and the design's fifth check, a held-out fold within repeated-CV spread, is a predictive accuracy. Both are named failures. | **Fail** |

## Three findings behind the table

**The silent failure does not survive vendoring.** The difficulty claim was that
`ingest_all.py` exits 0 having ingested nothing. That is true, and it happens only
when a raw file is absent. The same design vendors every raw file at the path the code
expects, for good reasons (two sources are unreachable from a sandbox). With the files
present there is nothing silent to notice. The two constraints cannot both hold:
unvendored, the episode scores network luck; vendored, it scores the quick start.
Removing one file on purpose to restore the trap is an injected defect, the family that
closed because its difficulty is whatever we chose to withhold.

**Two of the five verified properties are not properties of the artifact.** The
1,508-row genome match and the 22-gene anticodon check both reproduce exactly
(1,508/1,508 with the 8 minus-strand genes complemented, 22/22). Both read
`data/reference/mt_trna_structure.tsv` and `chrM.fa`, which are committed inputs. The
agent generates neither, so both pass for the policy that does nothing.

**The design's checks miss the one failure that really is silent.** p3 (ViennaRNA never
installed, because its import is lazy and its absence is a WARNING) and p6 (annotation
file absent) both exit 0 and produce a 667-row export with correct row counts that
round-trips from its own store. They pass B1 to B7, the checks the design lists. Only
B8 and B9, exact annotation coverage and identity with the reference export, see them.
A verifier built from the design as written would have paid 1.0 for both. For
comparison, a missing variant source (p5) is not silent at the artifact level at all:
the exporter dies with `KeyError: 'label'` and writes nothing.

## What a repeats measurement would and would not show

A model can only score at or below the script here, so repeats would measure whether a
frontier model fumbles an easy task, not whether the task is hard and fair. If it is
run anyway, the score is one pass/fail per attempt and should be reported as k of n
with the exact interval, not a mean:

| Attempts | Outcome | 95% exact interval | Reads as |
|---|---|---|---|
| 3 | 3 of 3 | 0.29 to 1.00 | nothing |
| 5 | 5 of 5 | 0.48 to 1.00 | cannot exclude 0.65 |
| 5 | 0 of 5 | 0.00 to 0.52 | below 0.65 |
| 7 | 7 of 7 | 0.59 to 1.00 | still cannot exclude 0.65 two-sided; 0.65^7 = 0.049 one-sided |
| 10 | 10 of 10 | 0.69 to 1.00 | above 0.65 |

Five is the floor for a number that is not one of four values, but it resolves only a
failure-heavy result. Resolving a pass rate to plus or minus 0.1 takes **97 attempts**
at 0.5, **88** at 0.65 and **35** at 0.9 (95% half-width), or 25, 23 and 9 for one
standard error.

## Limits of this run

- **MitoMap and MitoTIP were not vendored.** `mitomap.org` is blocked from this
  container and sits behind bot protection, so the reference run here ingested ClinVar
  (667 rows, release downloaded 2026-12-21) and gnomAD only. The recorded counts are
  therefore not the final episode's. The verdict does not depend on them: the quick
  start reads all four files by the same fixed paths, and it is how the repository's
  owner produces the export.
- **The clean container is a fresh checkout and a fresh virtual environment**, not a
  rebuilt image.
- The repository's test suite is now 232 passed and 1 skipped after one install, not
  the 204 and 15 recorded earlier.
