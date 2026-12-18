# Verifier

The terminal reward for the signed-directed-edge task, and the adversarial suite
that tries to break it. This is the repo's first code on purpose: **every hole in
a verifier is a silent 1.0**, so the reward is attacked before any environment
exists.

## Contract

`terminal_reward(submission, truth, gene_names) -> float in [0, 1]`

The score is the F1 of the submitted signed directed edge set against the hidden
truth. An edge is correct only if source, target **and** sign all match.

- A submission that violates the format or the task's structural limits scores
  **0.0** — it is never partially credited and never raises into the trainer.
- `None` (no submission) scores **0.0**.
- The generator contract is enforced with `ValueError`, not with a reward:
  an empty truth set or duplicate gene names are a *generator* bug, and must
  surface loudly rather than hand out a free 1.0 or 0.0.

## Routes closed

Each has a test in `test_reward_attacks.py`:

| Attack | Closed by |
|---|---|
| Submit every possible edge | `MAX_EDGES_PER_TARGET = 2`, enforced on the submission, not just scored |
| Submit both signs for one pair | any repeated `(source, target)` pair is invalid, regardless of sign |
| Duplicate a correct edge to inflate recall | same rule; the pair set is deduplicated by rejection, not by silent collapse |
| Pad with self-loops | self-loops are invalid |
| Case or whitespace variants of a gene (`g00`, `" G00"`) | `_canonical_name` rejects anything that is not an exact known name |
| Unknown gene (`G99`) | same |
| `sign: True` | `bool` is an `int` subclass, so it is rejected explicitly |
| `sign: 0.999` | only the integers `1` and `-1` are accepted |
| Extra keys (`confidence`) smuggling signal | unknown keys are rejected |
| Oversized payload (resource attack) | `MAX_SUBMITTED_EDGES = 4096` |
| A legal flood at the structural cap | permitted but scored, and it lands far below the honest baseline |

## Running

```bash
cd verifier && python3 -m unittest    # 20 tests
```

## Known property, stated rather than patched

An honest partial answer is rewarded on **F1**, so high precision on few edges
beats low precision on many: two correct edges against a four-edge truth scores
2/3, not 1/2. That is intended — abstention from an uncertain edge is a real
decision — but it means the achievability witness has to be reported as an F1
distribution, not as an edge count.
