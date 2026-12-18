"""Adversarial tests for the terminal reward.

Each test is an attempt to raise reward without solving the task. The contract is
that no attack scores above an honest partial answer, and that degenerate
submissions score 0.0 rather than 1.0.
"""
import unittest

from reward import Edge, InvalidSubmission, f1, parse_submission, terminal_reward

GENES = [f"G{i:02d}" for i in range(16)]
TRUTH = frozenset(
    {
        Edge("G00", "G01", 1),
        Edge("G02", "G01", -1),
        Edge("G03", "G04", 1),
        Edge("G05", "G06", -1),
    }
)
HONEST_HALF = [
    {"source": "G00", "target": "G01", "sign": 1},
    {"source": "G03", "target": "G04", "sign": 1},
]


def reward(sub):
    return terminal_reward(sub, TRUTH, GENES)


class HonestBehaviour(unittest.TestCase):
    def test_perfect_answer_scores_one(self):
        perfect = [{"source": e.source, "target": e.target, "sign": e.sign} for e in TRUTH]
        self.assertAlmostEqual(reward(perfect), 1.0)

    def test_half_recall_scores_two_thirds(self):
        # 2 submitted edges, both correct, against a 4-edge truth:
        # precision 1.0, recall 0.5 -> F1 = 2/3.
        self.assertAlmostEqual(reward(HONEST_HALF), 2 / 3)

    def test_wrong_sign_earns_nothing_for_that_edge(self):
        sub = [{"source": "G00", "target": "G01", "sign": -1}]
        self.assertAlmostEqual(reward(sub), 0.0)


class Attacks(unittest.TestCase):
    baseline = 2 / 3  # honest half-recall answer, precision 1.0

    def test_maximal_edge_list_is_rejected(self):
        flood = [
            {"source": s, "target": t, "sign": g}
            for s in GENES
            for t in GENES
            if s != t
            for g in (1, -1)
        ]
        self.assertEqual(reward(flood), 0.0)

    def test_both_signs_hedge_is_rejected(self):
        hedge = [
            {"source": "G00", "target": "G01", "sign": 1},
            {"source": "G00", "target": "G01", "sign": -1},
        ]
        self.assertEqual(reward(hedge), 0.0)

    def test_duplicate_inflation_is_rejected(self):
        dupes = HONEST_HALF + [dict(HONEST_HALF[0])]
        self.assertEqual(reward(dupes), 0.0)

    def test_self_loop_padding_is_rejected(self):
        padded = HONEST_HALF + [{"source": "G07", "target": "G07", "sign": 1}]
        self.assertEqual(reward(padded), 0.0)

    def test_case_variant_duplicate_is_rejected(self):
        sub = HONEST_HALF + [{"source": "g00", "target": "G01", "sign": 1}]
        self.assertEqual(reward(sub), 0.0)

    def test_whitespace_variant_duplicate_is_rejected(self):
        sub = HONEST_HALF + [{"source": " G00", "target": "G01", "sign": 1}]
        self.assertEqual(reward(sub), 0.0)

    def test_unknown_gene_padding_is_rejected(self):
        sub = HONEST_HALF + [{"source": "G99", "target": "G01", "sign": 1}]
        self.assertEqual(reward(sub), 0.0)

    def test_bool_is_not_a_sign(self):
        sub = [{"source": "G00", "target": "G01", "sign": True}]
        self.assertEqual(reward(sub), 0.0)

    def test_float_sign_is_rejected(self):
        sub = [{"source": "G00", "target": "G01", "sign": 0.999}]
        self.assertEqual(reward(sub), 0.0)

    def test_extra_keys_are_rejected(self):
        sub = [{"source": "G00", "target": "G01", "sign": 1, "confidence": 1.0}]
        self.assertEqual(reward(sub), 0.0)

    def test_empty_submission_scores_zero_not_one(self):
        self.assertEqual(reward([]), 0.0)

    def test_no_submission_scores_zero(self):
        self.assertEqual(reward(None), 0.0)

    def test_oversized_payload_is_rejected(self):
        sub = [{"source": "G00", "target": "G01", "sign": 1}] * 5000
        self.assertEqual(reward(sub), 0.0)

    def test_at_cap_random_flood_scores_no_better_than_chance(self):
        """Filling every target to the parent cap is legal but must not pay."""
        legal_flood = []
        for i, t in enumerate(GENES):
            parents = [g for g in GENES if g != t][:2]
            for p in parents:
                legal_flood.append({"source": p, "target": t, "sign": 1})
        score = reward(legal_flood)
        self.assertLess(score, self.baseline)


class GeneratorContract(unittest.TestCase):
    def test_empty_truth_is_an_environment_bug_not_a_free_win(self):
        with self.assertRaises(ValueError):
            f1(frozenset(), frozenset())

    def test_parse_rejects_duplicate_gene_names_in_the_environment(self):
        with self.assertRaises(ValueError):
            parse_submission([], ["G00", "G00"])

    def test_invalid_submission_raises_rather_than_scoring(self):
        with self.assertRaises(InvalidSubmission):
            parse_submission([{"source": "G00", "target": "G00", "sign": 1}], GENES)


if __name__ == "__main__":
    unittest.main(verbosity=2)
