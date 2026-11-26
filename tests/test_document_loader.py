import unittest
import json
import copy
import tempfile
import pymupdf

from pathlib import Path

from modules.document_loader import (
    load_single_document,
    load_approved_documents,
    split_into_passages,
    validate_registry
)


class TestDocumentLoader(unittest.TestCase):

    def setUp(self):
        """
        Prepare an isolated knowledge base before each test.
        """

        self.temp_directory = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp_directory.cleanup)

        self.base_folder = (
            Path(self.temp_directory.name) / "knowledge_base"
        )

        self.registry_path = (
            Path(self.temp_directory.name) / "registry.json"
        )

        self.providers = {
            "JPS",
            "NWC",
            "FLOW",
            "DIGICEL"
        }

        self.registry = {"documents": []}

        # Create temporary documents for all four providers

        for provider in sorted(self.providers):

            folder = self.base_folder / provider.lower()

            folder.mkdir(parents=True)

            filename = f"sample_{provider.lower()}.txt"

            file_path = folder / filename

            file_path.write_text(
                "FICTIONAL TEST DOCUMENT. "
                "This document contains sample utility "
                "information for testing EIDO's document "
                "processing and information retrieval system.",
                encoding="utf-8"
            )

            self.registry["documents"].append({
                "document_id": f"{provider}-TEST-001",
                "provider": provider,
                "filename": filename,
                "title": "Fictional Test Document",
                "category": "service_support",
                "source_type": "fictional_test",
                "source_url": None,
                "approval_status": "test_only",
                "version": "1.0"
            })

        self.registry_path.write_text(
            json.dumps(self.registry),
            encoding="utf-8"
        )

        self.documents = load_approved_documents(
            registry_path=self.registry_path,
            base_folder=self.base_folder,
            test_mode=True
        )

    # AT01 — Registry validation

    def test_01_valid_registry(self):

        result = validate_registry(
            self.registry,
            self.base_folder
        )

        self.assertTrue(result)

    # AT02 — TXT extraction

    def test_02_txt_extraction(self):

        document_path = (
            self.base_folder / "jps" / "sample_jps.txt"
        )

        documents = load_single_document(document_path)

        self.assertEqual(len(documents), 1)

        self.assertEqual(documents[0]["provider"], "JPS")

        self.assertTrue(documents[0]["text"].strip())

    # AT03 — PDF extraction

    def test_03_pdf_extraction(self):

        pdf_path = (
            self.base_folder / "jps" / "sample_test.pdf"
        )

        with pymupdf.open() as pdf:

            page = pdf.new_page()

            page.insert_text(
                (72, 72),
                "Fictional EIDO test document page one."
            )

            page = pdf.new_page()

            page.insert_text(
                (72, 72),
                "Fictional EIDO test document page two."
            )

            pdf.save(pdf_path)

        documents = load_single_document(pdf_path)

        self.assertEqual(len(documents), 2)

        self.assertEqual(documents[0]["page"], 1)

        self.assertEqual(documents[1]["page"], 2)

        self.assertIn(
            "page one",
            documents[0]["text"]
        )

        self.assertIn(
            "page two",
            documents[1]["text"]
        )

    # AT04 — Multi-provider loading

    def test_04_provider_loading(self):

        providers = {
            document["provider"]
            for document in self.documents
        }

        self.assertEqual(providers, self.providers)

    # AT05 — Production isolation

    def test_05_production_isolation(self):

        documents = load_approved_documents(
            registry_path=self.registry_path,
            base_folder=self.base_folder,
            test_mode=False
        )

        self.assertEqual(documents, [])

    # AT06 — Passage splitting

    def test_06_passage_splitting(self):

        passages = split_into_passages(
            self.documents,
            chunk_size=15,
            overlap=5
        )

        self.assertGreater(len(passages), 0)

        providers = {
            passage["provider"]
            for passage in passages
        }

        self.assertEqual(providers, self.providers)

        for passage in passages:

            self.assertLessEqual(
                len(passage["text"].split()),
                15
            )

    # AT07 — Metadata preservation

    def test_07_metadata_preservation(self):

        passages = split_into_passages(self.documents)

        required_fields = {
            "passage_id",
            "document_id",
            "provider",
            "filename",
            "title",
            "category",
            "source_type",
            "source_url",
            "approval_status",
            "version",
            "page",
            "text"
        }

        self.assertGreater(len(passages), 0)

        for passage in passages:

            self.assertTrue(
                required_fields.issubset(passage.keys())
            )

            self.assertEqual(
                passage["source_type"],
                "fictional_test"
            )

            self.assertEqual(
                passage["approval_status"],
                "test_only"
            )

    # AT08 — Duplicate document IDs

    def test_08_duplicate_document_id(self):

        registry = copy.deepcopy(self.registry)

        duplicate = copy.deepcopy(
            registry["documents"][0]
        )

        registry["documents"].append(duplicate)

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate document ID"
        ):

            validate_registry(
                registry,
                self.base_folder
            )

    # AT09 — Invalid provider

    def test_09_invalid_provider(self):

        registry = copy.deepcopy(self.registry)

        registry["documents"][0]["provider"] = "UNKNOWN"

        with self.assertRaisesRegex(
            ValueError,
            "Invalid provider"
        ):

            validate_registry(
                registry,
                self.base_folder
            )

    # AT10 — Invalid chunk size

    def test_10_invalid_chunk_size(self):

        with self.assertRaises(ValueError):

            split_into_passages(
                self.documents,
                chunk_size=0
            )

    # AT11 — Invalid overlap

    def test_11_invalid_overlap(self):

        with self.assertRaises(ValueError):

            split_into_passages(
                self.documents,
                chunk_size=15,
                overlap=15
            )

    # AT12 — Unregistered corrupt file isolation

    def test_12_unregistered_file(self):

        invalid_pdf = (
            self.base_folder / "jps" / "unregistered.pdf"
        )

        invalid_pdf.write_text(
            "This is not a valid PDF.",
            encoding="utf-8"
        )

        documents = load_approved_documents(
            registry_path=self.registry_path,
            base_folder=self.base_folder,
            test_mode=True
        )

        self.assertEqual(len(documents), 4)

    # AT13 — Fictional document approval

    def test_13_fictional_document_approval(self):

        registry = copy.deepcopy(self.registry)

        registry["documents"][0]["approval_status"] = (
            "approved"
        )

        with self.assertRaisesRegex(
            ValueError,
            "Test document cannot be approved"
        ):

            validate_registry(
                registry,
                self.base_folder
            )

    # AT14 — Missing registered document

    def test_14_missing_document(self):

        registry = copy.deepcopy(self.registry)

        registry["documents"][0]["filename"] = (
            "missing_document.txt"
        )

        with self.assertRaises(FileNotFoundError):

            validate_registry(
                registry,
                self.base_folder
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)