# Fault-recovery measurement harness

Runs the executed fault-recovery design (`docs/fault-recovery/executed-fault-recovery-design.md`)
against a model driven by the unmodified Claude Code CLI in headless mode.

**What is measured.** The model *inside Claude Code*: Claude Code's own system prompt and default
tool set, minus WebSearch and WebFetch, with `prompt.txt` as the only user message. It is a
harness-and-model result and is not comparable to a bare API number.

**Layout of a run.** A fresh container from the `agent` image (bwa 0.7.19, samtools 1.25,
bcftools 1.25, python 3.12, Claude Code 2.1.353) on an internal Docker network whose only exit is
an allowlist proxy to the model API. The episode is copied to `/work`; the CLI is called once with
`claude -p --model claude-fable-5-2 --output-format stream-json --verbose
--dangerously-skip-permissions --disallowedTools WebSearch WebFetch --strict-mcp-config
--no-session-persistence`; then `results/`, `REFUSAL.json` and small text files are copied out and
classified by `verifier.py` in the separate `builder` image, which the agent never sees.

**Billing.** The container receives no host environment, so no API key can reach it. Its only
credential is the signed-in CLI's file. Every transcript's first line records `apiKeySource`; the
runner aborts unless it is `none`.

**Differences from the prototype**, all recorded here because they define the number:
- Reads were re-sliced from the same public GIAB BAMs (`fetch_data.sh`); md5s are pinned in
  `expected_md5.txt`. HG001 is published only at 300x and is subsampled (`-s 1.162`). Shipped
  pipeline gives 1 / 171 / 193 de novo candidates (prototype: 1 / 171 / 192).
- The verifier's closed cause list is dropped and a refusal names an input, as the design
  recommended. Accepted names for a sample: its id, its role as written in the shipped sheet, or
  either of its read files.
- Read names are not renumbered (harmless for these two faults, per the design).

`./run.sh` prints usage. `schedule.txt` is the fixed 15-run order (5 blocks of the 3 episodes,
shuffled with seed 20261221).
