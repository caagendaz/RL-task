"""Second entry point: episodes whose deliverable is an artifact, not a submission.

`reward.terminal_reward` assumes a submission object -- a structured answer the
agent hands over. An episode whose deliverable is a file (a built table, a
pipeline output) does not fit it, and should not be forced to: the artifact has
to be *read* before anything can be scored, and reading is itself an attack
surface that a submission object does not have.

The split this module enforces, and the reason it is a separate entry point:

  generator fault    -> raise (ValueError). Truth is absent or malformed. The
                        harness must never report success for an absence.
  agent fault        -> 0.0. The artifact is missing, unreadable, fails a
                        structural check, or was not regenerated. Never an
                        exception, so it cannot crash the trainer, and never
                        partial credit.
  artifact readable  -> score it.

`structural_checks` are tolerance-free by construction: row counts, required
columns, ID uniqueness, join rates, value domains. Each returns True or False,
never a number compared against a typed-in threshold -- a hand-set tolerance is
the same error one level down. Any metric that needs a tolerance belongs in the
scored quantity, where the tolerance is derived from the episode's own repeated
measurement and kept private, not in these gates.
"""
from __future__ import annotations

import os
from typing import Callable, Mapping, Sequence


class ArtifactRejected(Exception):
    """The artifact is not a legal deliverable. The caller records zero."""


def _require_truth(truth) -> None:
    if truth is None:
        raise ValueError("truth is None: generator fault, not an agent fault")
    if hasattr(truth, "__len__") and len(truth) == 0:
        raise ValueError("truth is empty: an empty target can never be a free 1.0")


def score_artifact(
    path: str | None,
    truth,
    *,
    load: Callable[[str], object],
    structural_checks: Sequence[tuple[str, Callable[[object], bool]]],
    score: Callable[[object, object], float],
    provenance: Callable[[str], bool] | None = None,
) -> tuple[float, Mapping[str, str]]:
    """Return (reward in [0, 1], report).

    `load` parses the artifact. `structural_checks` are named predicates, all of
    which must pass. `score` produces the reward from the parsed artifact and the
    truth. `provenance`, when given, must confirm the artifact was regenerated in
    this run rather than carried over from the episode's inputs -- a file copied
    from the inputs can satisfy every structural check.

    Exceptions out of `load`, a check, or `score` are agent faults and become
    0.0. Only a generator fault raises.
    """
    _require_truth(truth)

    if path is None:
        return 0.0, {"outcome": "no artifact submitted"}
    if not isinstance(path, str) or not path:
        return 0.0, {"outcome": "artifact path is not a usable string"}
    if not os.path.isfile(path):
        return 0.0, {"outcome": f"artifact not found at {path}"}
    if os.path.getsize(path) == 0:
        # The exit-0 case: a pipeline that ingested nothing still completes.
        return 0.0, {"outcome": "artifact is empty"}

    if provenance is not None:
        try:
            regenerated = provenance(path)
        except Exception as exc:  # noqa: BLE001 - an agent fault, never a crash
            return 0.0, {"outcome": f"provenance check failed: {exc}"}
        if not regenerated:
            return 0.0, {"outcome": "artifact was not regenerated in this run"}

    try:
        loaded = load(path)
    except Exception as exc:  # noqa: BLE001
        return 0.0, {"outcome": f"artifact could not be parsed: {exc}"}

    for name, check in structural_checks:
        try:
            ok = check(loaded)
        except Exception as exc:  # noqa: BLE001
            return 0.0, {"outcome": f"structural check {name!r} errored: {exc}"}
        if not ok:
            return 0.0, {"outcome": f"structural check {name!r} failed"}

    try:
        value = score(loaded, truth)
    except Exception as exc:  # noqa: BLE001
        return 0.0, {"outcome": f"scoring failed: {exc}"}

    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"score returned {value!r}, not a number: generator fault")
    value = float(value)
    if value != value or value < 0.0 or value > 1.0:  # NaN or out of range
        raise ValueError(f"score returned {value!r}, outside [0, 1]: generator fault")
    return value, {"outcome": "scored"}
