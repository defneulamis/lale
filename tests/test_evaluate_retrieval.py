import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from evaluate_retrieval import query_metrics, evaluate


class TestEvaluation(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(query_metrics(["2", "1"], {"1"}, 2), (0.5, 1.0, 0.5))

    def test_miss(self):
        self.assertEqual(query_metrics([], {"1"}, 3), (0, 0, 0))

    def test_duplicate(self):
        self.assertEqual(query_metrics(["1", "1"], {"1"}, 2), (0.5, 1, 1))

    def test_negative_and_ambiguous(self):
        rows = [
            {"Query": "a", "RelevantIDs": "1", "Category": "exact"},
            {"Query": "b", "RelevantIDs": "", "Category": "hard_negative"},
            {"Query": "c", "RelevantIDs": "", "Category": "ambiguous"},
        ]
        result = evaluate(rows, lambda q: [({"ID": "1"}, 1)], 1)
        self.assertEqual(result["mrr_at_k"], 1)
        self.assertEqual(result["negative_query_false_positive_rate"], 1)
        self.assertEqual(result["negative_queries"], 1)
