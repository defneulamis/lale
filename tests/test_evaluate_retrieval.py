import io
import sys
from contextlib import redirect_stdout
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

    def test_details_preserve_metrics_and_show_ambiguous_queries(self):
        rows = [
            {"Query": "door", "RelevantIDs": "2", "Category": "paraphrase"},
            {"Query": "no match", "RelevantIDs": "", "Category": "hard_negative"},
            {"Query": "unclear", "RelevantIDs": "", "Category": "ambiguous"},
        ]
        entries = [
            {"ID": "1", "English": "Locked", "Turkish": "Kilitli"},
            {"ID": "2", "English": "Open", "Turkish": "Açık"},
            {"ID": "3", "English": "Closed", "Turkish": "Kapalı"},
        ]

        def retrieve(query):
            return [(entry, 0.8) for entry in entries]

        output = io.StringIO()
        with redirect_stdout(output):
            result = evaluate(rows, retrieve, 2, details=True)
        self.assertEqual(result, evaluate(rows, retrieve, 2))
        self.assertEqual(result["negative_queries"], 1)
        report = output.getvalue()
        self.assertIn("first hit at rank 2", report)
        self.assertIn("Open -> Açık", report)
        self.assertNotIn("Kapalı", report)
        self.assertIn("hard_negative | false positive", report)
        self.assertIn("ambiguous | not scored", report)

    def test_details_distinguish_miss_from_correct_abstention(self):
        rows = [
            {"Query": "door", "RelevantIDs": "1", "Category": "exact"},
            {"Query": "greeting", "RelevantIDs": "", "Category": "unapproved"},
        ]
        output = io.StringIO()
        with redirect_stdout(output):
            result = evaluate(rows, lambda query: [], 1, details=True)
        self.assertEqual(result["negative_query_false_positive_rate"], 0)
        self.assertIn("exact | miss", output.getvalue())
        self.assertIn("unapproved | correct abstention", output.getvalue())
        self.assertEqual(output.getvalue().count("No suggestions"), 2)

    def test_summary_does_not_retrieve_ambiguous_queries(self):
        rows = [{"Query": "unclear", "RelevantIDs": "", "Category": "ambiguous"}]
        result = evaluate(rows, lambda query: self.fail("Unexpected search"), 3)
        self.assertEqual(result["positive_queries"], 0)
        self.assertEqual(result["negative_queries"], 0)
