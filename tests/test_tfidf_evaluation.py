import json
import tempfile
import unittest
from pathlib import Path

from config import DEFAULT_RELEVANCE_THRESHOLD
from modules.evaluation_runner import load_evaluation_dataset
from modules.tfidf_evaluation import export_comparison, refusal_metrics


class TestTfidfEvaluation(unittest.TestCase):
    def test_refusal_confusion_counts_and_empty_rates(self):
        expected = [True, True, True, False, False]
        predicted = [True, True, False, True, False]
        result = refusal_metrics(expected, predicted)
        self.assertEqual(result["supported_accepted"], 2)
        self.assertEqual(result["supported_refused"], 1)
        self.assertEqual(result["unsupported_accepted"], 1)
        self.assertEqual(result["unsupported_refused"], 1)
        self.assertEqual(result["accuracy"], 0.6)
        self.assertEqual(result["unsupported_refusal_rate"], 0.5)
        self.assertIsNone(refusal_metrics([], [])["supported_acceptance_rate"])

    def test_comparison_uses_frozen_data_and_exports_separately(self):
        with tempfile.TemporaryDirectory() as folder:
            result = export_comparison(folder)
            comparison = json.loads(result.read_text(encoding="utf-8"))
            self.assertEqual(
                {p.name for p in Path(folder).iterdir()},
                {"tfidf_comparison.json", "tfidf_cosine_results.csv", "tfidf_cosine_summary.csv"},
            )
            with self.assertRaises(FileExistsError):
                export_comparison(folder)

        self.assertEqual(comparison["total_passages"], 4)
        self.assertEqual(comparison["retrieval"]["keyword"]["hit_rate_at_1"], 11 / 12)
        self.assertEqual(comparison["retrieval"]["tfidf_cosine"]["cross_provider_leakage_count"], 0)
        self.assertEqual(len(comparison["decisions"]), 20)
        selected = next(
            row for row in comparison["threshold_sweep"] if row["threshold"] == DEFAULT_RELEVANCE_THRESHOLD
        )
        self.assertEqual(selected["full_backend"]["unsupported_refused"], 8)
        self.assertEqual(selected["full_backend"]["supported_accepted"], 12)
        labelled_ids = {
            question["question_id"]: question["relevant_passage_ids"]
            for question in load_evaluation_dataset()["questions"]
        }
        for row in comparison["decisions"]:
            self.assertEqual(row["cited_passage_ids"], labelled_ids[row["question_id"]])
