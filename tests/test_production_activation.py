"""Regression checks for approval, provenance, and application retrieval."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pymupdf
from streamlit.testing.v1 import AppTest

from config import PROJECT_ROOT
from modules.activation_evaluation import evaluate_activation
from modules.backend import EidoBackend, answer_utility_question
from modules.production_corpus import load_production_passages
from modules.response_handler import supporting_excerpt
from modules.support_routing import named_providers
import test_production_corpus


class TestActivationCorpus(unittest.TestCase):
    def setUp(self):
        self.fixture = test_production_corpus.TestProductionCorpus()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        (self.fixture.folder / "general").mkdir()

    def add(self, scope, text, filename="source.txt", **metadata):
        path = self.fixture.folder / scope.lower() / filename
        path.write_text(text, encoding="utf-8")
        return self.fixture.record(scope, filename, **metadata)

    def test_approved_pdf_and_duplicate_extracted_txt(self):
        location = self.fixture.folder / "jps" / "guide.pdf"
        with pymupdf.open() as document:
            document.new_page().insert_text((72, 72), "Read the sample electricity meter.")
            document.new_page().insert_text((72, 72), "Report the sample power outage.")
            document.save(location)
        duplicate = self.add("JPS", "READ the sample electricity meter.\n Report the sample power outage.")
        bad = self.add("FLOW", "  \n  ?!  ")
        supported = self.add("NWC", "Read the sample water meter.")
        self.fixture.save(self.fixture.record("JPS", location.name), duplicate, bad, supported)
        passages, failed = load_production_passages(self.fixture.registry, self.fixture.folder)
        self.assertEqual(failed, {"JPS", "FLOW"})
        self.assertEqual(
            [(row["provider"], row["filename"], row["page"]) for row in passages],
            [("JPS", "guide.pdf", 1), ("JPS", "guide.pdf", 2), ("NWC", "source.txt", 1)],
        )
        answer = self.fixture.backend().answer("Report the sample power outage", "JPS")
        self.assertEqual(answer["sources"][0]["page"], 2)

    def test_summary_requires_provenance_and_matching_hash(self):
        row = self.add("JPS", "A sample electricity meter is read.", content_kind="prepared_summary")
        self.fixture.save(row)
        self.assertEqual(self.fixture.backend().answer("electricity meter", "JPS")["reason"], "knowledge_base_unavailable")
        path = self.fixture.folder / "jps" / row["filename"]
        row.update(source_url="https://example.invalid/original#page=3", source_section="Original p. 3",
                   sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.fixture.save(row)
        citation = self.fixture.backend().answer("electricity meter", "JPS")["sources"][0]
        self.assertEqual(citation["source_section"], "Original p. 3")
        self.assertEqual(citation["content_kind"], "prepared_summary")
        path.write_text("A changed example of an electricity meter.", encoding="utf-8")
        answer = self.fixture.backend().answer("electricity meter", "JPS")
        self.assertEqual(answer["reason"], "knowledge_base_unavailable")
        self.assertEqual(answer["sources"], [])

    def test_registry_refresh_and_approval_enforcement(self):
        pending = self.add("GENERAL", "Prepare an emergency kit with a flashlight.", approval_status="pending_review")
        self.fixture.save(pending)
        with patch("modules.backend.PRODUCTION_REGISTRY", self.fixture.registry), patch(
            "modules.backend.PRODUCTION_CORPUS", self.fixture.folder
        ):
            self.assertEqual(answer_utility_question("Prepare an emergency kit")["reason"], "empty_knowledge_base")
            self.fixture.save({**pending, "approval_status": "approved"})
            general = answer_utility_question("Prepare an emergency kit")
            self.assertEqual([source["provider"] for source in general["sources"]], ["GENERAL"])
            self.assertEqual(answer_utility_question("Prepare an emergency kit", "JPS")["reason"], "empty_knowledge_base")
            self.fixture.save()
            self.assertEqual(answer_utility_question("Prepare an emergency kit")["reason"], "empty_knowledge_base")

    def test_summary_sentences_and_utility_word_forms_keep_their_citation(self):
        row = self.add(
            "NWC", "Apply for a supply connection at the sample office. Customer care handles interruptions.",
            content_kind="prepared_summary", source_url="https://example.invalid/guide", source_section="Supply options",
        )
        self.fixture.save(row)
        passages, failed = load_production_passages(self.fixture.registry, self.fixture.folder)
        self.assertFalse(failed)
        self.assertEqual(len(passages), 2)
        response = self.fixture.backend().answer("Supply connection applications", "NWC")
        self.assertTrue(response["found"])
        source = response["sources"][0]
        self.assertTrue(source["passage_id"].endswith("-S1"))
        self.assertEqual(source["evidence"], "Apply for a supply connection at the sample office.")
        self.assertFalse(self.fixture.backend().answer("Interruption applications", "NWC")["found"])

    def test_home_and_all_four_provider_screens_share_registry(self):
        rows = [
            self.add(scope, f"Pay a bill through the {scope} synthetic service desk.",
                     source_url=f"https://example.invalid/{scope}", content_kind="prepared_summary",
                     source_section="Synthetic billing section")
            for scope in ("JPS", "NWC", "FLOW", "DIGICEL")
        ]
        self.fixture.save(*rows)
        with patch.dict("os.environ", {"EIDO_MODE": "production"}), patch(
            "modules.backend.PRODUCTION_REGISTRY", self.fixture.registry
        ), patch("modules.backend.PRODUCTION_CORPUS", self.fixture.folder):
            for scope in ("JPS", "NWC", "FLOW", "DIGICEL"):
                with self.subTest(scope=scope):
                    screen = scope.title() if scope in {"FLOW", "DIGICEL"} else scope
                    app = AppTest.from_file(PROJECT_ROOT / "app.py", default_timeout=30)
                    app.query_params["provider"] = screen
                    app.run()
                    app.selectbox(key=f"{screen}_suggestion").select("Bills & payments").run()
                    app.button(key=f"{screen}_ask_suggestion").click().run()
                    self.assertFalse(app.exception)
                    self.assertTrue(any("Project-prepared summary" in text.value for text in app.text))
                    links = [markdown.value for markdown in app.markdown if "https://example.invalid/" in markdown.value]
                    self.assertEqual(links, [f"[Open source](https://example.invalid/{scope})"])
            app = AppTest.from_file(PROJECT_ROOT / "app.py", default_timeout=30).run()
            app.toggle(key="eido_home_support").set_value(True).run()
            app.chat_input[0].set_value("How can I pay a bill for Flow and Digicel?").run()
            self.assertFalse(app.exception)
            links = [item.value for item in app.markdown if "https://example.invalid/" in item.value]
            self.assertEqual(links, ["[Open source](https://example.invalid/FLOW)", "[Open source](https://example.invalid/DIGICEL)"])
            self.fixture.save(*rows[:-1])
            partial = answer_utility_question("How can I pay a bill for Flow and Digicel?")
            self.assertEqual(partial["reason"], "partial_provider_evidence")
            self.assertEqual([source["provider"] for source in partial["sources"]], ["FLOW"])

    def test_offline_candidate_evaluation_never_activates_drafts(self):
        self.fixture.save()
        registry = self.fixture.registry
        corpus = self.fixture.folder
        before = registry.read_bytes()
        with patch("modules.activation_evaluation.PRODUCTION_REGISTRY", registry), patch(
            "modules.activation_evaluation.PRODUCTION_CORPUS", corpus
        ), patch("modules.backend.PRODUCTION_REGISTRY", registry), patch(
            "modules.backend.PRODUCTION_CORPUS", corpus
        ):
            report = evaluate_activation()
        self.assertEqual(registry.read_bytes(), before)
        self.assertEqual(report["production_registered"], 0)
        self.assertEqual(report["supported_production"]["measured_cases"], 0)
        self.assertTrue(all(case["passed"] for case in report["production_guardrails"]))
        comparison = report["offline_candidate_review"]["comparison"]
        stage = comparison["sentences_and_word_forms"]
        self.assertGreater(stage["complete_evidence"], comparison["whole_summary"]["complete_evidence"])
        self.assertEqual(stage["references_checked"], stage["reference_metadata_valid"])
        self.assertFalse(stage["potential_false_positives"])


class TestRelationshipEvidence(unittest.TestCase):
    def test_common_provider_abbreviations_preserve_scopes(self):
        self.assertEqual(named_providers("Help with J.P.S., N.W.C., and Jamaica Public Service"), ("JPS", "NWC"))
        self.assertEqual(named_providers("Report an outage to JPSCo"), ("JPS",))
        self.assertEqual(named_providers("How can I reduce water flow?"), ())

    def test_direct_identifier_lookup_stops_before_retrieval(self):
        with patch.object(EidoBackend, "from_registry") as loader:
            response = answer_utility_question("What is the account number for my mobile service?", "Digicel")
            self.assertEqual(response["reason"], "account_specific")
            self.assertFalse(response["sources"])
            loader.assert_not_called()

    def test_air_conditioning_and_second_utility_paraphrase(self):
        demo = EidoBackend.from_registry(mode="demo")
        for question in (
            "How does air-conditioning affect electricity consumption?",
            "How can a/c influence electricity use?",
            "How does air conditioner usage affect electricity use?",
        ):
            with self.subTest(question=question):
                answer = demo.answer(question, "JPS")
                self.assertTrue(answer["found"])
                self.assertIn("increase electricity consumption", answer["answer"])
        question = "How can repairing a leak change water consumption?"
        self.assertTrue(supporting_excerpt(question, "Repairing a leak can reduce water consumption.", "production"))

    def test_unsupported_cooccurrence_does_not_establish_relationship(self):
        question = "How does air-conditioning affect electricity consumption?"
        for passage in (
            "Air-conditioning equipment needs maintenance. Electric heaters can increase electricity consumption.",
            "Air-conditioning is common, but water heaters can increase electricity consumption.",
            "Air-conditioning does not affect electricity consumption.",
            "Air-conditioning can increase appliance depreciation under heavy electricity consumption.",
            "Electricity consumption can increase while air-conditioning is in use.",
        ):
            with self.subTest(passage=passage):
                for mode in ("demo", "production"):
                    self.assertFalse(supporting_excerpt(question, passage, mode))
