import os
import tempfile
import unittest

from artifact import score_artifact

TRUTH = {"rows": 10}


def load_int(path):
    with open(path) as fh:
        return int(fh.read().strip())


def score_exact(loaded, truth):
    return 1.0 if loaded == truth["rows"] else 0.0


CHECKS = [("positive", lambda loaded: loaded > 0)]


def run(path, **kw):
    kw.setdefault("load", load_int)
    kw.setdefault("structural_checks", CHECKS)
    kw.setdefault("score", score_exact)
    return score_artifact(path, TRUTH, **kw)


class ArtifactOutcomes(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def write(self, text, name="out.txt"):
        path = os.path.join(self.dir, name)
        with open(path, "w") as fh:
            fh.write(text)
        return path

    def test_correct_artifact_scores_one(self):
        value, report = run(self.write("10"))
        self.assertEqual(value, 1.0)
        self.assertEqual(report["outcome"], "scored")

    def test_no_artifact_scores_zero(self):
        self.assertEqual(run(None)[0], 0.0)

    def test_missing_file_scores_zero(self):
        self.assertEqual(run(os.path.join(self.dir, "absent.txt"))[0], 0.0)

    def test_empty_file_scores_zero(self):
        # A pipeline that ingested nothing still exits 0.
        value, report = run(self.write(""))
        self.assertEqual(value, 0.0)
        self.assertIn("empty", report["outcome"])

    def test_unparseable_artifact_scores_zero_without_raising(self):
        value, report = run(self.write("not a number"))
        self.assertEqual(value, 0.0)
        self.assertIn("could not be parsed", report["outcome"])

    def test_failed_structural_check_scores_zero(self):
        value, report = run(self.write("-3"))
        self.assertEqual(value, 0.0)
        self.assertIn("positive", report["outcome"])

    def test_erroring_structural_check_scores_zero(self):
        def boom(_):
            raise RuntimeError("bad check")

        value, report = run(self.write("10"), structural_checks=[("boom", boom)])
        self.assertEqual(value, 0.0)
        self.assertIn("errored", report["outcome"])

    def test_carried_over_artifact_scores_zero(self):
        value, report = run(self.write("10"), provenance=lambda _: False)
        self.assertEqual(value, 0.0)
        self.assertIn("not regenerated", report["outcome"])

    def test_scoring_failure_is_an_agent_fault(self):
        def boom(_loaded, _truth):
            raise RuntimeError("no")

        self.assertEqual(run(self.write("10"), score=boom)[0], 0.0)


class GeneratorFaults(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "out.txt")
        with open(self.path, "w") as fh:
            fh.write("10")

    def test_none_truth_raises(self):
        with self.assertRaises(ValueError):
            score_artifact(self.path, None, load=load_int,
                           structural_checks=CHECKS, score=score_exact)

    def test_empty_truth_raises(self):
        with self.assertRaises(ValueError):
            score_artifact(self.path, {}, load=load_int,
                           structural_checks=CHECKS, score=score_exact)

    def test_out_of_range_score_raises(self):
        with self.assertRaises(ValueError):
            run(self.path, score=lambda _l, _t: 1.7)

    def test_nan_score_raises(self):
        with self.assertRaises(ValueError):
            run(self.path, score=lambda _l, _t: float("nan"))

    def test_boolean_score_raises(self):
        with self.assertRaises(ValueError):
            run(self.path, score=lambda _l, _t: True)


if __name__ == "__main__":
    unittest.main()
