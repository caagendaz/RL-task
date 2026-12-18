"""Terminal reward for the long-horizon graph-submission RL task.

Scored quantity: signed directed edge F1 between the submitted edge set and the
hidden graph. Reward is terminal only -- an episode that does not end in a valid
submit scores 0.0.

This module is deliberately paranoid. Every rule below exists because it closes a
way of raising the score without doing the task; `test_reward_attacks.py` holds an
attack for each. The normaliser convention follows EVALUATION.md: an invalid
action is an invalid episode and records zero, not partial credit.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

MAX_EDGES_PER_TARGET = 2  # must match the generator's parent-count constraint
MAX_SUBMITTED_EDGES = 4096  # hard payload cap, independent of n


class InvalidSubmission(Exception):
    """The submission is not a legal answer. The caller records zero."""


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    sign: int


def _canonical_name(value, known: frozenset[str]) -> str:
    if not isinstance(value, str):
        raise InvalidSubmission(f"gene name must be a string, got {type(value).__name__}")
    name = value.strip()
    if name != value:
        raise InvalidSubmission(f"gene name {value!r} has surrounding whitespace")
    if name not in known:
        raise InvalidSubmission(f"unknown gene {name!r}")
    return name


def _canonical_sign(value) -> int:
    # bool is an int subclass; reject it explicitly so True cannot pass as +1.
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidSubmission(f"sign must be the integer 1 or -1, got {value!r}")
    if value not in (1, -1):
        raise InvalidSubmission(f"sign must be 1 or -1, got {value!r}")
    return value


def parse_submission(edges: Sequence[dict], gene_names: Iterable[str]) -> frozenset[Edge]:
    """Validate a submitted edge list and return it as a canonical set.

    Raises InvalidSubmission on anything that is not a legal answer.
    """
    known = frozenset(gene_names)
    if len(known) != len(list(gene_names)):
        raise ValueError("gene_names contains duplicates; fix the environment, not the policy")
    if not isinstance(edges, (list, tuple)):
        raise InvalidSubmission("edges must be a list")
    if len(edges) > MAX_SUBMITTED_EDGES:
        raise InvalidSubmission(f"submission has {len(edges)} edges, cap is {MAX_SUBMITTED_EDGES}")

    seen_pairs: dict[tuple[str, str], int] = {}
    per_target: dict[str, int] = {}
    out: set[Edge] = set()
    for item in edges:
        if not isinstance(item, dict):
            raise InvalidSubmission(f"each edge must be an object, got {type(item).__name__}")
        extra = set(item) - {"source", "target", "sign"}
        if extra:
            raise InvalidSubmission(f"unexpected edge keys: {sorted(extra)}")
        try:
            source = _canonical_name(item["source"], known)
            target = _canonical_name(item["target"], known)
            sign = _canonical_sign(item["sign"])
        except KeyError as exc:
            raise InvalidSubmission(f"edge missing key {exc}") from None
        if source == target:
            raise InvalidSubmission(f"self-loop on {source}")
        pair = (source, target)
        if pair in seen_pairs:
            # Covers both exact duplicates and the both-signs hedge.
            raise InvalidSubmission(f"edge {source}->{target} submitted more than once")
        seen_pairs[pair] = sign
        per_target[target] = per_target.get(target, 0) + 1
        if per_target[target] > MAX_EDGES_PER_TARGET:
            raise InvalidSubmission(
                f"target {target} has {per_target[target]} parents, cap is {MAX_EDGES_PER_TARGET}"
            )
        out.add(Edge(source, target, sign))
    return frozenset(out)


def f1(predicted: frozenset[Edge], truth: frozenset[Edge]) -> float:
    if not truth:
        raise ValueError("hidden graph is empty; the generator must not produce this")
    if not predicted:
        return 0.0
    tp = len(predicted & truth)
    if tp == 0:
        return 0.0
    precision = tp / len(predicted)
    recall = tp / len(truth)
    return 2 * precision * recall / (precision + recall)


def terminal_reward(
    submission: Sequence[dict] | None,
    truth: frozenset[Edge],
    gene_names: Iterable[str],
) -> float:
    """Reward for a finished episode. None means the policy never submitted."""
    if submission is None:
        return 0.0
    try:
        predicted = parse_submission(submission, gene_names)
    except InvalidSubmission:
        return 0.0
    return f1(predicted, truth)
