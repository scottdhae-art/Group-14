import unittest
import tempfile
import csv
import json

from pathlib import Path
from copy import deepcopy

from modules.evaluation_runner import run_evaluation

from modules.evaluation_export import (
    prepare_output_directory,
    export_evaluation_report
)


class TestEvaluationExport(unittest.TestCase):

    # ==================================================
    # TEST FIXTURE
    # ==================================================

    @classmethod
    def setUpClass(cls):

        cls.report = run_evaluation()

    def setUp(self):

        self.temp_directory = tempfile.TemporaryDirectory()

        self.addCleanup(
            self.temp_directory.cleanup
        )

        self.output_directory = Path(
            self.temp_directory.name
        ) / "results"

    def read_csv(self, file_path):

        with Path(file_path).open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            return list(csv.DictReader(file))

    def export_report(self):

        return export_evaluation_report(
            self.report,
            output_directory=self.output_directory
        )

    # ==================================================
    # TEST 1: OUTPUT DIRECTORY CREATION
    # ==================================================

    def test_output_directory_creation(self):

        self.assertFalse(
            self.output_directory.exists()
        )

        directory = prepare_output_directory(
            self.output_directory
        )

        self.assertTrue(directory.is_dir())

        self.assertEqual(
            directory,
            self.output_directory
        )

    # ==================================================
    # TEST 2: CSV FILE CREATION
    # ==================================================

    def test_csv_file_creation(self):

        files = self.export_report()

        self.assertTrue(
            files["results_path"].is_file()
        )

        self.assertTrue(
            files["summary_path"].is_file()
        )

        self.assertEqual(
            files["results_path"].name,
            "keyword_baseline_results.csv"
        )

        self.assertEqual(
            files["summary_path"].name,
            "keyword_baseline_summary.csv"
        )

    # ==================================================
    # TEST 3: INDIVIDUAL QUESTION COUNT
    # ==================================================

    def test_individual_question_count(self):

        files = self.export_report()

        rows = self.read_csv(
            files["results_path"]
        )

        self.assertEqual(len(rows), 20)

        question_ids = {
            row["question_id"]
            for row in rows
        }

        self.assertEqual(
            len(question_ids),
            20
        )

    # ==================================================
    # TEST 4: SUMMARY RECORD COUNT
    # ==================================================

    def test_summary_record_count(self):

        files = self.export_report()

        rows = self.read_csv(
            files["summary_path"]
        )

        self.assertEqual(len(rows), 1)

        self.assertEqual(
            int(rows[0]["total_questions"]),
            20
        )

        self.assertEqual(
            int(rows[0]["answerable_questions"]),
            12
        )

        self.assertEqual(
            int(rows[0]["decline_questions"]),
            8
        )

    # ==================================================
    # TEST 5: EXPORTED PERFORMANCE ACCURACY
    # ==================================================

    def test_exported_performance_accuracy(self):

        files = self.export_report()

        summary = self.read_csv(
            files["summary_path"]
        )[0]

        self.assertAlmostEqual(
            float(summary["hit_rate_at_1"]),
            11 / 12
        )

        self.assertAlmostEqual(
            float(summary["precision_at_3"]),
            11 / 36
        )

        self.assertAlmostEqual(
            float(summary["unsupported_retrieval_rate"]),
            0.75
        )

        self.assertEqual(
            int(summary["cross_provider_leakage_count"]),
            0
        )

    # ==================================================
    # TEST 6: PASSAGE IDENTIFIER SERIALISATION
    # ==================================================

    def test_passage_identifier_serialisation(self):

        files = self.export_report()

        rows = self.read_csv(
            files["results_path"]
        )

        original_results = {
            result["question_id"]: result
            for result in self.report["results"]
        }

        for row in rows:

            original = original_results[
                row["question_id"]
            ]

            self.assertEqual(
                json.loads(row["relevant_passage_ids"]),
                original["relevant_passage_ids"]
            )

            self.assertEqual(
                json.loads(row["retrieved_passage_ids"]),
                original["retrieved_passage_ids"]
            )

    # ==================================================
    # TEST 7: NON-APPLICABLE METRICS
    # ==================================================

    def test_non_applicable_metrics(self):

        files = self.export_report()

        rows = self.read_csv(
            files["results_path"]
        )

        decline_rows = [
            row
            for row in rows
            if row["expected_action"] == "decline"
        ]

        self.assertEqual(
            len(decline_rows),
            8
        )

        metric_fields = [
            "precision_at_1",
            "precision_at_3",
            "recall_at_1",
            "recall_at_3",
            "hit_at_1",
            "hit_at_3",
            "reciprocal_rank_at_3"
        ]

        for row in decline_rows:

            for field in metric_fields:

                self.assertEqual(
                    row[field],
                    ""
                )

    # ==================================================
    # TEST 8: EXPERIMENT TIMESTAMP CONSISTENCY
    # ==================================================

    def test_experiment_timestamp_consistency(self):

        files = self.export_report()

        results = self.read_csv(
            files["results_path"]
        )

        summary = self.read_csv(
            files["summary_path"]
        )[0]

        timestamp = summary[
            "evaluation_timestamp"
        ]

        self.assertTrue(timestamp)

        self.assertTrue(
            all(
                row["evaluation_timestamp"] == timestamp
                for row in results
            )
        )

    # ==================================================
    # TEST 9: OVERWRITE PROTECTION
    # ==================================================

    def test_overwrite_protection(self):

        files = self.export_report()

        original_results = (
            files["results_path"].read_bytes()
        )

        original_summary = (
            files["summary_path"].read_bytes()
        )

        with self.assertRaises(FileExistsError):

            self.export_report()

        self.assertEqual(
            files["results_path"].read_bytes(),
            original_results
        )

        self.assertEqual(
            files["summary_path"].read_bytes(),
            original_summary
        )

    # ==================================================
    # TEST 10: EXPLICIT OVERWRITE
    # ==================================================

    def test_explicit_overwrite(self):

        files = self.export_report()

        modified_report = deepcopy(
            self.report
        )

        modified_report["dataset_version"] = (
            "overwrite_test"
        )

        export_evaluation_report(
            modified_report,
            output_directory=self.output_directory,
            overwrite=True
        )

        summary = self.read_csv(
            files["summary_path"]
        )[0]

        results = self.read_csv(
            files["results_path"]
        )

        self.assertEqual(
            summary["dataset_version"],
            "overwrite_test"
        )

        self.assertTrue(
            all(
                row["dataset_version"] == "overwrite_test"
                for row in results
            )
        )

    # ==================================================
    # TEST 11: INVALID ALGORITHM NAME
    # ==================================================

    def test_invalid_algorithm_name(self):

        invalid_report = deepcopy(
            self.report
        )

        invalid_report["algorithm"] = "../invalid"

        with self.assertRaises(ValueError):

            export_evaluation_report(
                invalid_report,
                output_directory=self.output_directory
            )

        self.assertEqual(
            list(self.output_directory.iterdir()),
            []
        )

    # ==================================================
    # TEST 12: ALGORITHM EXPORT ISOLATION
    # ==================================================

    def test_algorithm_export_isolation(self):

        baseline_files = self.export_report()

        original_results = (
            baseline_files["results_path"].read_bytes()
        )

        original_summary = (
            baseline_files["summary_path"].read_bytes()
        )

        alternative_report = deepcopy(
            self.report
        )

        alternative_report["algorithm"] = (
            "alternative_algorithm_test"
        )

        alternative_files = export_evaluation_report(
            alternative_report,
            output_directory=self.output_directory
        )

        self.assertTrue(
            alternative_files["results_path"].is_file()
        )

        self.assertTrue(
            alternative_files["summary_path"].is_file()
        )

        self.assertNotEqual(
            baseline_files["results_path"],
            alternative_files["results_path"]
        )

        self.assertEqual(
            baseline_files["results_path"].read_bytes(),
            original_results
        )

        self.assertEqual(
            baseline_files["summary_path"].read_bytes(),
            original_summary
        )

        self.assertEqual(
            len(list(self.output_directory.glob("*.csv"))),
            4
        )


if __name__ == "__main__":

    unittest.main()