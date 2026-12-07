"""Production retrieval regressions for related evidence and explicit question parts."""

import unittest
from unittest.mock import patch

from modules.backend import EidoBackend, answer_utility_question
from modules.production_evidence import normalize_lookup, question_parts
from modules.response_handler import is_account_request
from modules.support_routing import infer_provider, named_providers
import test_production_corpus


class TestOptimizedEvidence(unittest.TestCase):
    def setUp(self):
        self.fixture = test_production_corpus.TestProductionCorpus()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def store(self, provider, filename, text, section="Sample procedure"):
        path = self.fixture.folder / provider.lower() / filename
        path.write_text(text, encoding="utf-8")
        return self.fixture.record(
            provider, filename, source_url="https://example.invalid/" + filename,
            source_section=section, content_kind="prepared_summary",
        )

    def test_linked_evidence_has_exact_separate_references(self):
        first = "The net billing application is for eligible renewable generators."
        second = "The application requires a certified drawing and proof of ownership."
        row = self.store("JPS", "guide.txt", f"{first} {second}", section="Licence procedure, p. 2")
        self.fixture.save(row)
        answer = self.fixture.backend().answer("What documents are required for a net billing application?", "JPS")
        self.assertFalse(answer["found"])
        answer = self.fixture.backend().answer("What drawing does a net billing application require?", "JPS")
        self.assertTrue(answer["found"])
        self.assertEqual([item["evidence"] for item in answer["sources"]], [first, second])
        self.assertEqual([item["passage_id"].rsplit("-", 1)[1] for item in answer["sources"]], ["S1", "S2"])
        self.assertTrue(all(item["source_section"] == "Licence procedure, p. 2" for item in answer["sources"]))

    def test_context_does_not_bridge_paragraphs_or_other_documents(self):
        first = "The net billing application is for eligible renewable generators."
        second = "The application requires a certified drawing and proof of ownership."
        one = self.store("JPS", "requirements.txt", first + "\n\n" + second)
        two = self.store("JPS", "other.txt", second)
        self.fixture.save(one, two)
        question = "What drawing does a net billing application require?"
        self.assertFalse(self.fixture.backend().answer(question, "JPS")["found"])

    def test_multipart_routes_each_provider_and_reports_incomplete_part(self):
        rows = [
            self.store("FLOW", "payment.txt", "Pay a bill through the sample kiosk."),
            self.store("DIGICEL", "outage.txt", "Report a mobile service interruption through the sample chat."),
        ]
        self.fixture.save(*rows)
        engine = self.fixture.backend()
        with patch.object(EidoBackend, "from_registry", return_value=engine) as load:
            answer = answer_utility_question("How can I pay a Flow bill, and how do I report a Digicel mobile service interruption?")
            self.assertTrue(answer["found"])
            self.assertEqual([item["provider"] for item in answer["sources"]], ["FLOW", "DIGICEL"])
            load.assert_called_once()
        with patch.object(EidoBackend, "from_registry", return_value=engine):
            answer = answer_utility_question("How can I pay a bill, and what is the monthly catering fee?", "Flow")
        self.assertFalse(answer["found"])
        self.assertEqual(answer["reason"], "partial_question_evidence")
        self.assertIn("Part 2", answer["answer"])
        self.assertEqual({item["provider"] for item in answer["sources"]}, {"FLOW"})

    def test_private_and_urgent_parts_stop_before_retrieval(self):
        with patch.object(EidoBackend, "from_registry") as load:
            result = answer_utility_question("How do I pay a bill? What is my account number?", "JPS")
            self.assertEqual(result["reason"], "account_specific")
            result = answer_utility_question("How do I pay a bill? An exposed wire is hanging from a pole.", "JPS")
            self.assertEqual(result["reason"], "urgent_safety")
            self.assertFalse(result["sources"])
            load.assert_not_called()

    def test_qualification_and_order_are_preserved(self):
        clause = "After payment of arrears, contact customer care for residential service reconnection."
        row = self.store("JPS", "arrears.txt", clause)
        self.fixture.save(row)
        engine = self.fixture.backend()
        result = engine.answer("How do I reconnect residential service after paying arrears?", "JPS")
        self.assertTrue(result["found"])
        self.assertEqual(result["sources"][0]["evidence"], clause)
        self.assertFalse(engine.answer("How do I reconnect residential service before paying arrears?", "JPS")["found"])
        self.assertFalse(engine.answer("Can I get residential service reconnection without paying arrears?", "JPS")["found"])

    def test_normalization_keeps_distinct_products_and_scope(self):
        self.assertEqual(normalize_lookup("LIGHT BILL, power cut, water lock-off, AC"),
                         "electricity bill, electricity outage, water interruption, air conditioning")
        self.assertIn("digicelplus", normalize_lookup("Digicel+ home service"))
        self.assertNotIn("digicelplus", normalize_lookup("Digicel mobile service"))
        self.assertEqual(infer_provider("How do I pay a light bill?"), ("JPS",))
        self.assertEqual(named_providers("Can a flow restrictor reduce water usage?"), ())
        self.assertFalse(is_account_request("Can I get more time to pay my JPS bill?", "production"))
        self.assertTrue(is_account_request("What is my outstanding JPS bill balance?", "production"))
        self.assertEqual(len(question_parts("What are the dates and fees for the application?")), 1)
