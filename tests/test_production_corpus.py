import json
import tempfile
import unittest
from pathlib import Path

from modules.backend import EidoBackend
from modules.production_corpus import load_production_passages


class TestProductionCorpus(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.registry = self.root / "registry.json"
        self.folder = self.root / "corpus"
        for provider in ("jps", "nwc", "flow", "digicel"):
            (self.folder / provider).mkdir(parents=True)

    def record(self, provider, filename="source.txt", **changes):
        return {
            "provider": provider, "filename": filename, "document_id": f"{provider}-{filename}",
            "title": "Synthetic public test", "category": "test", "source_type": "official_public_document",
            "source_origin": "Synthetic unit test", "source_url": None, "version": "1",
            "review_status": "reviewed", "approval_status": "approved", **changes,
        }

    def save(self, *records):
        self.registry.write_text(json.dumps({"documents": records}), encoding="utf-8")

    def backend(self):
        return EidoBackend.from_registry(registry_path=self.registry, base_folder=self.folder)

    def test_approved_metadata_and_optional_url(self):
        self.save(self.record("JPS"), self.record("NWC", source_url="https://example.invalid/water"))
        for provider in ("jps", "nwc"):
            (self.folder / provider / "source.txt").write_text("Read the meter after recording usage.", encoding="utf-8")
        backend = self.backend()
        for provider, url in [("JPS", None), ("NWC", "https://example.invalid/water")]:
            with self.subTest(provider=provider):
                response = backend.answer("Read the meter", provider)
                self.assertTrue(response["found"])
                source = response["sources"][0]
                self.assertEqual(source["provider"], provider)
                self.assertEqual(source["source_origin"], "Synthetic unit test")
                self.assertEqual(source["review_status"], "reviewed")
                self.assertEqual(source["source_url"], url)

    def test_excludes_fictional_pending_and_unreviewed_records_before_open(self):
        self.save(
            self.record("JPS", "fictional.txt", source_type="fictional_test"),
            self.record("NWC", "pending.txt", approval_status="pending_review"),
            self.record("FLOW", "unreviewed.txt", review_status="pending_review"),
            self.record("DIGICEL", "rejected.txt", approval_status="rejected"),
        )
        self.assertEqual(load_production_passages(self.registry, self.folder), ([], set()))

    def test_failed_files_do_not_disable_other_providers_or_eligible_sources(self):
        self.save(
            self.record("JPS", "missing.txt"), self.record("NWC", "bad.pdf"),
            self.record("NWC"), self.record("FLOW", "../nwc/source.txt"),
        )
        (self.folder / "nwc" / "bad.pdf").write_bytes(b"broken")
        (self.folder / "nwc" / "source.txt").write_text("Water supply reductions are published weekly.", encoding="utf-8")
        backend = self.backend()
        self.assertEqual(backend.answer("Water supply reductions", "JPS")["reason"], "knowledge_base_unavailable")
        self.assertEqual(backend.answer("Water supply reductions", "Flow")["reason"], "knowledge_base_unavailable")
        self.assertEqual(backend.answer("Water supply reductions", "Digicel")["reason"], "empty_knowledge_base")
        response = backend.answer("Water supply reductions", "NWC")
        self.assertTrue(response["found"])
        self.assertEqual([source["provider"] for source in response["sources"]], ["NWC"])

    def test_duplicate_and_unsafe_metadata_remain_unavailable(self):
        self.save(
            self.record("JPS", document_id="duplicate"),
            self.record("NWC", document_id="duplicate"),
            self.record("FLOW", source_url="https://user@example.invalid/water"),
        )
        passages, failed = load_production_passages(self.registry, self.folder)
        self.assertFalse(passages)
        self.assertEqual(failed, {"JPS", "NWC", "FLOW"})

    def test_public_help_and_timing_evidence(self):
        self.save(self.record("JPS"))
        (self.folder / "jps" / "source.txt").write_text(
            "Find the amount due on your bill in the summary. "
            "A fixed service charge applies to the bill. "
            "The account statement is issued monthly.",
            encoding="utf-8",
        )
        backend = self.backend()
        self.assertTrue(backend.answer("Where can I find the amount due on a bill?", "JPS")["found"])
        self.assertEqual(backend.answer("When is my electricity due date?", "JPS")["reason"], "account_specific")
        self.assertFalse(backend.answer("When is there a fixed service charge?", "JPS")["found"])
        self.assertTrue(backend.answer("When is the account statement issued?", "JPS")["found"])
        self.assertFalse(backend.answer("How much is the fixed service charge?", "JPS")["found"])
