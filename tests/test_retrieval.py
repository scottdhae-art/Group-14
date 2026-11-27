import unittest
import copy
import json
import tempfile

from pathlib import Path

from modules.retrieval import (
    preprocess_text,
    keyword_similarity,
    rank_passages,
    filter_passages_by_provider,
    retrieve_by_provider
)

from modules.document_loader import (
    load_approved_documents,
    split_into_passages
)


class TestRetrieval(unittest.TestCase):

    def setUp(self):
        """
        Prepare controlled fictional passages before
        each retrieval test.
        """

        self.passages = [
            {
                "passage_id": "JPS-001",
                "provider": "JPS",
                "filename": "sample_jps.txt",
                "page": 1,
                "text": "Reduce electricity bill using efficient appliances."
            },
            {
                "passage_id": "JPS-002",
                "provider": "JPS",
                "filename": "sample_jps.txt",
                "page": 1,
                "text": "Electricity consumption is measured in kWh."
            },
            {
                "passage_id": "NWC-001",
                "provider": "NWC",
                "filename": "sample_nwc.txt",
                "page": 1,
                "text": "Reduce water bill by repairing leaking pipes."
            },
            {
                "passage_id": "FLOW-001",
                "provider": "FLOW",
                "filename": "sample_flow.txt",
                "page": 1,
                "text": "Restart broadband equipment to restore internet connectivity."
            },
            {
                "passage_id": "DIGICEL-001",
                "provider": "DIGICEL",
                "filename": "sample_digicel.txt",
                "page": 1,
                "text": "Check mobile data settings and network signal strength."
            }
        ]

    # ==================================================
    # TEXT PREPROCESSING TESTS
    # ==================================================

    # RT01 — Basic tokenisation

    def test_01_basic_tokenisation(self):

        result = preprocess_text(
            "How can I reduce my electricity bill?"
        )

        expected = [
            "how", "can", "i", "reduce",
            "my", "electricity", "bill"
        ]

        self.assertEqual(result, expected)

    # RT02 — Case normalisation

    def test_02_case_normalisation(self):

        result = preprocess_text("JPS NWC FLOW DIGICEL")

        self.assertEqual(
            result,
            ["jps", "nwc", "flow", "digicel"]
        )

    # RT03 — Numerical preservation

    def test_03_numerical_preservation(self):

        result = preprocess_text("Usage was 250 kWh.")

        self.assertIn("250", result)
        self.assertIn("kwh", result)

    # RT04 — Empty text

    def test_04_empty_text(self):

        self.assertEqual(preprocess_text(""), [])

    # RT05 — Invalid input

    def test_05_invalid_input(self):

        with self.assertRaises(TypeError):

            preprocess_text(12345)

    # ==================================================
    # KEYWORD SIMILARITY TESTS
    # ==================================================

    # RT06 — Complete keyword match

    def test_06_complete_match(self):

        score = keyword_similarity(
            "electricity bill",
            "Reduce electricity bill"
        )

        self.assertEqual(score, 1.0)

    # RT07 — Partial keyword match

    def test_07_partial_match(self):

        score = keyword_similarity(
            "reduce electricity bill",
            "Electricity consumption"
        )

        self.assertAlmostEqual(score, 1 / 3)

    # RT08 — No keyword match

    def test_08_no_match(self):

        score = keyword_similarity(
            "electricity bill",
            "Damaged water pipes"
        )

        self.assertEqual(score, 0.0)

    # RT09 — Duplicate keywords

    def test_09_duplicate_keywords(self):

        score = keyword_similarity(
            "electricity electricity bill",
            "electricity bill"
        )

        self.assertEqual(score, 1.0)

    # RT10 — Empty question

    def test_10_empty_question(self):

        score = keyword_similarity(
            "",
            "Electricity bill"
        )

        self.assertEqual(score, 0.0)

    # RT11 — Empty passage

    def test_11_empty_passage(self):

        score = keyword_similarity(
            "Electricity bill",
            ""
        )

        self.assertEqual(score, 0.0)

    # ==================================================
    # PASSAGE RANKING TESTS
    # ==================================================

    # RT12 — Descending passage ranking

    def test_12_passage_ranking(self):

        results = rank_passages(
            "reduce electricity bill",
            self.passages
        )

        scores = [
            passage["score"]
            for passage in results
        ]

        self.assertEqual(
            scores,
            sorted(scores, reverse=True)
        )

        self.assertEqual(
            results[0]["passage_id"],
            "JPS-001"
        )

    # RT13 — Top-K retrieval

    def test_13_top_k_retrieval(self):

        results = rank_passages(
            "reduce electricity bill",
            self.passages,
            top_k=2
        )

        self.assertEqual(len(results), 2)

    # RT14 — Zero-relevance exclusion

    def test_14_zero_relevance(self):

        results = rank_passages(
            "astronomy telescope",
            self.passages
        )

        self.assertEqual(results, [])

    # RT15 — Original metadata preservation

    def test_15_metadata_preservation(self):

        original = copy.deepcopy(self.passages)

        results = rank_passages(
            "electricity bill",
            self.passages
        )

        self.assertEqual(self.passages, original)

        self.assertGreater(len(results), 0)

        for result in results:

            self.assertIn("score", result)
            self.assertIn("provider", result)
            self.assertIn("filename", result)
            self.assertIn("page", result)

            source = next(
                passage for passage in original
                if passage["passage_id"] == result["passage_id"]
            )

            for key, value in source.items():

                self.assertEqual(result[key], value)

    # RT16 — Invalid Top-K

    def test_16_invalid_top_k(self):

        with self.assertRaises(ValueError):

            rank_passages(
                "electricity",
                self.passages,
                top_k=0
            )

    # ==================================================
    # PROVIDER FILTERING TESTS
    # ==================================================

    # RT17 — Provider filtering

    def test_17_provider_filtering(self):

        results = filter_passages_by_provider(
            self.passages,
            "JPS"
        )

        self.assertEqual(len(results), 2)

        for passage in results:

            self.assertEqual(
                passage["provider"],
                "JPS"
            )

    # RT18 — Provider normalisation

    def test_18_provider_normalisation(self):

        results = filter_passages_by_provider(
            self.passages,
            " flow "
        )

        self.assertEqual(len(results), 1)

        self.assertEqual(
            results[0]["provider"],
            "FLOW"
        )

    # RT19 — Unsupported provider

    def test_19_unsupported_provider(self):

        with self.assertRaises(ValueError):

            filter_passages_by_provider(
                self.passages,
                "UNKNOWN"
            )

    # RT20 — Missing provider metadata

    def test_20_missing_provider(self):

        passages = [
            {"text": "Electricity bill"}
        ]

        with self.assertRaises(ValueError):

            filter_passages_by_provider(
                passages,
                "JPS"
            )

    # RT21 — Cross-provider isolation

    def test_21_cross_provider_isolation(self):

        results = retrieve_by_provider(
            "water bill",
            self.passages,
            "JPS"
        )

        self.assertGreater(len(results), 0)

        for passage in results:

            self.assertEqual(
                passage["provider"],
                "JPS"
            )

        # A query matching only another provider
        # must return no results.

        results = retrieve_by_provider(
            "leaking pipes",
            self.passages,
            "JPS"
        )

        self.assertEqual(results, [])

    # RT22 — All four providers

    def test_22_all_providers(self):

        questions = {
            "JPS": "electricity",
            "NWC": "water",
            "FLOW": "broadband",
            "DIGICEL": "mobile data"
        }

        for provider, question in questions.items():

            with self.subTest(provider=provider):

                results = retrieve_by_provider(
                    question,
                    self.passages,
                    provider
                )

                self.assertGreater(len(results), 0)

                for passage in results:

                    self.assertEqual(
                        passage["provider"],
                        provider
                    )

    # RT23 — Empty knowledge base

    def test_23_empty_knowledge_base(self):

        results = retrieve_by_provider(
            "electricity bill",
            [],
            "JPS"
        )

        self.assertEqual(results, [])

    # RT24 — Provider-specific ranking

    def test_24_provider_ranking(self):

        results = retrieve_by_provider(
            "reduce electricity bill",
            self.passages,
            "JPS",
            top_k=1
        )

        self.assertEqual(len(results), 1)

        self.assertEqual(
            results[0]["passage_id"],
            "JPS-001"
        )

        self.assertEqual(
            results[0]["score"],
            1.0
        )

    # ==================================================
    # DOCUMENT LOADER INTEGRATION TEST
    # ==================================================

    # RT25 — End-to-end retrieval

    def test_25_document_loader_integration(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            base_folder = (
                Path(temp_dir) / "knowledge_base"
            )

            provider_folder = base_folder / "jps"

            provider_folder.mkdir(parents=True)

            document_path = (
                provider_folder / "sample_jps.txt"
            )

            document_path.write_text(
                "FICTIONAL TEST DOCUMENT. "
                "Reduce electricity consumption by "
                "using energy efficient appliances.",
                encoding="utf-8"
            )

            registry = {
                "documents": [
                    {
                        "document_id": "JPS-TEST-001",
                        "provider": "JPS",
                        "filename": "sample_jps.txt",
                        "title": "Fictional Energy Test",
                        "category": "energy_conservation",
                        "source_type": "fictional_test",
                        "source_url": None,
                        "approval_status": "test_only",
                        "version": "1.0"
                    }
                ]
            }

            registry_path = (
                Path(temp_dir) / "registry.json"
            )

            registry_path.write_text(
                json.dumps(registry),
                encoding="utf-8"
            )

            documents = load_approved_documents(
                registry_path=registry_path,
                base_folder=base_folder,
                test_mode=True
            )

            passages = split_into_passages(documents)

            results = retrieve_by_provider(
                "electricity consumption",
                passages,
                "JPS"
            )

            self.assertGreater(len(results), 0)

            self.assertEqual(
                results[0]["provider"],
                "JPS"
            )

            self.assertEqual(
                results[0]["document_id"],
                "JPS-TEST-001"
            )

            self.assertEqual(
                results[0]["approval_status"],
                "test_only"
            )

            self.assertEqual(
                results[0]["score"],
                1.0
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)