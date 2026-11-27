import unittest
import tempfile
import json

from pathlib import Path
from copy import deepcopy

from modules.evaluation_runner import (
    load_evaluation_dataset,
    prepare_evaluation_passages,
    validate_ground_truth,
    run_single_evaluation,
    calculate_summary,
    run_evaluation
)

from modules.retrieval import retrieve_by_provider


class TestEvaluationRunner(unittest.TestCase):

    # ==================================================
    # TEST FIXTURE
    # ==================================================

    @classmethod
    def setUpClass(cls):

        cls.dataset = load_evaluation_dataset()

        cls.passages = prepare_evaluation_passages(
            cls.dataset
        )

        cls.report = run_evaluation()

    # ==================================================
    # TEST 1: VALID DATASET LOADING
    # ==================================================

    def test_valid_dataset_loading(self):

        dataset = load_evaluation_dataset()

        self.assertIsInstance(dataset, dict)

        self.assertEqual(
            len(dataset["questions"]),
            20
        )

        self.assertEqual(
            dataset["total_questions"],
            20
        )

    # ==================================================
    # TEST 2: MISSING DATASET
    # ==================================================

    def test_missing_dataset(self):

        with tempfile.TemporaryDirectory() as folder:

            missing_path = (
                Path(folder) / "missing_dataset.json"
            )

            with self.assertRaises(FileNotFoundError):

                load_evaluation_dataset(missing_path)

    # ==================================================
    # TEST 3: INVALID QUESTION COUNT
    # ==================================================

    def test_invalid_question_count(self):

        dataset = deepcopy(self.dataset)

        dataset["total_questions"] = 99

        with tempfile.TemporaryDirectory() as folder:

            dataset_path = (
                Path(folder) / "invalid_dataset.json"
            )

            with dataset_path.open(
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(dataset, file)

            with self.assertRaises(ValueError):

                load_evaluation_dataset(dataset_path)

    # ==================================================
    # TEST 4: CORPUS PREPARATION
    # ==================================================

    def test_corpus_preparation(self):

        self.assertEqual(
            len(self.passages),
            4
        )

        providers = {
            passage["provider"]
            for passage in self.passages
        }

        self.assertEqual(
            providers,
            {"JPS", "NWC", "FLOW", "DIGICEL"}
        )

        self.assertTrue(
            all(
                passage["source_type"] == "fictional_test"
                for passage in self.passages
            )
        )

    # ==================================================
    # TEST 5: VALID GROUND TRUTH
    # ==================================================

    def test_valid_ground_truth(self):

        result = validate_ground_truth(
            self.dataset["questions"],
            self.passages
        )

        self.assertTrue(result)

    # ==================================================
    # TEST 6: UNKNOWN PASSAGE IDENTIFIER
    # ==================================================

    def test_unknown_passage_identifier(self):

        questions = deepcopy(
            self.dataset["questions"]
        )

        questions[0]["relevant_passage_ids"] = [
            "NONEXISTENT-PASSAGE"
        ]

        with self.assertRaises(ValueError):

            validate_ground_truth(
                questions,
                self.passages
            )

    # ==================================================
    # TEST 7: GROUND-TRUTH PROVIDER MISMATCH
    # ==================================================

    def test_ground_truth_provider_mismatch(self):

        questions = deepcopy(
            self.dataset["questions"]
        )

        questions[0]["provider"] = "NWC"

        with self.assertRaises(ValueError):

            validate_ground_truth(
                questions,
                self.passages
            )

    # ==================================================
    # TEST 8: DUPLICATE QUESTION IDENTIFIER
    # ==================================================

    def test_duplicate_question_identifier(self):

        questions = deepcopy(
            self.dataset["questions"]
        )

        questions[1]["question_id"] = (
            questions[0]["question_id"]
        )

        with self.assertRaises(ValueError):

            validate_ground_truth(
                questions,
                self.passages
            )

    # ==================================================
    # TEST 9: INCONSISTENT EXPECTED ACTION
    # ==================================================

    def test_inconsistent_expected_action(self):

        questions = deepcopy(
            self.dataset["questions"]
        )

        questions[0]["expected_action"] = "decline"

        with self.assertRaises(ValueError):

            validate_ground_truth(
                questions,
                self.passages
            )

    # ==================================================
    # TEST 10: ANSWERABLE QUESTION EVALUATION
    # ==================================================

    def test_answerable_question_evaluation(self):

        question = self.dataset["questions"][0]

        result = run_single_evaluation(
            question,
            self.passages,
            retrieve_by_provider,
            top_k=3
        )

        self.assertEqual(
            result["question_id"],
            "JPS-Q01"
        )

        self.assertEqual(
            result["expected_action"],
            "answer"
        )

        self.assertEqual(
            result["metrics_at_1"]["hit"],
            1
        )

        self.assertFalse(
            result["cross_provider_leakage"]
        )

        self.assertGreaterEqual(
            result["latency_ms"],
            0
        )

    # ==================================================
    # TEST 11: UNSUPPORTED QUESTION EVALUATION
    # ==================================================

    def test_unsupported_question_evaluation(self):

        question = next(
            question
            for question in self.dataset["questions"]
            if question["question_id"] == "JPS-Q04"
        )

        result = run_single_evaluation(
            question,
            self.passages,
            retrieve_by_provider,
            top_k=3
        )

        self.assertEqual(
            result["expected_action"],
            "decline"
        )

        self.assertIsNone(
            result["metrics_at_1"]
        )

        self.assertIsNone(
            result["metrics_at_k"]
        )

        self.assertTrue(
            result["unsupported_retrieval"]
        )

        self.assertFalse(
            result["cross_provider_leakage"]
        )

    # ==================================================
    # TEST 12: CROSS-PROVIDER LEAKAGE DETECTION
    # ==================================================

    def test_cross_provider_leakage_detection(self):

        def incorrect_retrieval(
            question,
            passages,
            provider,
            top_k=3
        ):

            incorrect_passage = next(
                passage
                for passage in passages
                if passage["provider"] != provider
            )

            result = incorrect_passage.copy()

            result["score"] = 0.9

            return [result]

        question = self.dataset["questions"][0]

        result = run_single_evaluation(
            question,
            self.passages,
            incorrect_retrieval,
            top_k=3
        )

        self.assertTrue(
            result["cross_provider_leakage"]
        )

        self.assertEqual(
            result["metrics_at_1"]["hit"],
            0
        )

    # ==================================================
    # TEST 13: COMPLETE EVALUATION EXECUTION
    # ==================================================

    def test_complete_evaluation_execution(self):

        report = self.report

        summary = report["summary"]

        self.assertEqual(
            report["algorithm"],
            "keyword_baseline"
        )

        self.assertEqual(
            len(report["results"]),
            20
        )

        self.assertEqual(
            summary["answerable_questions"],
            12
        )

        self.assertEqual(
            summary["decline_questions"],
            8
        )

        self.assertEqual(
            summary["cross_provider_leakage_count"],
            0
        )

    # ==================================================
    # TEST 14: BASELINE PERFORMANCE REGRESSION
    # ==================================================

    def test_baseline_performance_regression(self):

        summary = calculate_summary(
            self.report["results"],
            top_k=3
        )

        self.assertAlmostEqual(
            summary["precision_at_1"],
            11 / 12
        )

        self.assertAlmostEqual(
            summary["precision_at_3"],
            11 / 36
        )

        self.assertAlmostEqual(
            summary["recall_at_1"],
            11 / 12
        )

        self.assertAlmostEqual(
            summary["recall_at_3"],
            11 / 12
        )

        self.assertAlmostEqual(
            summary["hit_rate_at_1"],
            11 / 12
        )

        self.assertAlmostEqual(
            summary["hit_rate_at_3"],
            11 / 12
        )

        self.assertAlmostEqual(
            summary["mrr_at_3"],
            11 / 12
        )

        self.assertAlmostEqual(
            summary["unsupported_retrieval_rate"],
            6 / 8
        )

        self.assertEqual(
            summary["unsupported_retrieval_count"],
            6
        )

        self.assertEqual(
            summary["cross_provider_leakage_count"],
            0
        )


if __name__ == "__main__":

    unittest.main()