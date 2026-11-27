import unittest
from unittest.mock import patch

from modules.backend import EidoBackend, answer_question


def registered_passage(text, *, status="approved", source_type="official_public_document"):
    return {
        "provider": "JPS", "text": text, "passage_id": "passage-1", "document_id": "source-1",
        "filename": "sample.txt", "title": "Meter Guide", "page": 2, "version": "1.0",
        "source_type": source_type, "approval_status": status, "source_url": "https://example.invalid/guide",
    }


class TestBackend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo = EidoBackend.from_registry(mode="demo")
        cls.production = EidoBackend.from_registry()

    def test_grounded_fictional_evidence_for_all_providers(self):
        examples = {
            "JPS": ("How can I reduce electricity usage?", "unnecessary electricity"),
            "NWC": ("How can I save water?", "repairing dripping taps"),
            "Flow": ("What should I check if the internet is not working?", "checking cable connections"),
            "Digicel": ("How can I troubleshoot mobile data?", "network signal strength"),
        }
        for provider, (question, expected) in examples.items():
            with self.subTest(provider=provider):
                response = self.demo.answer(question, provider)
                self.assertTrue(response["found"])
                self.assertIsNone(response["reason"])
                self.assertIn("Fictional demonstration content", response["answer"])
                source, = response["sources"]
                self.assertEqual(source["provider"], provider.upper())
                self.assertEqual(source["approval_status"], "test_only")
                self.assertIn(expected, source["evidence"].lower())
                self.assertIn(source["evidence"], response["answer"])
                self.assertTrue(source["passage_id"].startswith(provider.upper()))

    def test_production_does_not_fall_back_to_fictional_sources(self):
        response = self.production.answer("How can I conserve water?", "NWC")
        self.assertEqual(response["reason"], "empty_knowledge_base")
        self.assertEqual(response["sources"], [])

    def test_mode_and_approval_filters_with_a_mixed_index(self):
        approved = registered_passage("Read meter digits left to right.")
        fictional = registered_passage("Check electricity usage.", status="test_only", source_type="fictional_test")
        pending = registered_passage("Reset a router by unplugging it.", status="pending")
        mislabeled = registered_passage("Restart the water pump.", source_type="fictional_test")
        rows = [approved, fictional, pending, mislabeled]
        live = EidoBackend(rows, threshold=0)
        demo = EidoBackend(rows, mode="demo", threshold=0)
        answer = live.answer("How do I read the meter?", "JPS")
        self.assertTrue(answer["found"])
        self.assertEqual(answer["sources"][0]["document_id"], "source-1")
        self.assertEqual(answer["sources"][0]["source_url"], "https://example.invalid/guide")
        self.assertFalse(live.answer("Check electricity usage", "JPS")["found"])
        self.assertFalse(live.answer("Restart the water pump", "JPS")["found"])
        self.assertFalse(live.answer("Reset a router", "JPS")["found"])
        self.assertFalse(demo.answer("Read the meter", "JPS")["found"])
        self.assertTrue(demo.answer("Check electricity usage", "JPS")["found"])

    def test_fictional_demo_and_unknown_source_types_are_ineligible_for_production(self):
        fictional = registered_passage("Read meter digits.", source_type="fictional_demo")
        unknown = registered_passage("Read meter digits.", source_type=None)
        backend = EidoBackend([fictional, unknown], threshold=0)
        self.assertEqual(backend.answer("Read meter digits", "JPS")["reason"], "empty_knowledge_base")
        demo = EidoBackend([{**fictional, "approval_status": "test_only"}], mode="demo", threshold=0)
        self.assertTrue(demo.answer("Read meter digits", "JPS")["found"])

    def test_refusal_reasons_and_no_sources(self):
        cases = (
            ("How do I configure a router?", "JPS", "no_relevance"),
            ("How can I check my account balance?", "FLOW", "account_specific"),
            ("When will water service return to my community?", "NWC", "unsupported_question"),
            ("Can leaking pipes save water and fix a computer?", "NWC", "unsupported_question"),
            ("Where do I check mobile data settings?", "DIGICEL", "unsupported_question"),
            ("What does the internet package cost?", "FLOW", "below_threshold"),
        )
        for question, provider, reason in cases:
            with self.subTest(question=question):
                response = self.demo.answer(question, provider)
                self.assertEqual(response["reason"], reason)
                self.assertFalse(response["found"])
                self.assertEqual(response["sources"], [])
                self.assertIn("official support channels", response["answer"])

    def test_supported_question_below_configured_threshold(self):
        strict = EidoBackend.from_registry(mode="demo", threshold=1)
        self.assertEqual(strict.answer("How can I save water?", "NWC")["reason"], "below_threshold")
        exact = EidoBackend([registered_passage("Read meter.")], threshold=1)
        self.assertTrue(exact.answer("Read meter", "JPS")["found"])

    def test_invalid_inputs_and_knowledge_base_failure(self):
        for invalid in (None, 123, "   ", "x" * 1201):
            self.assertEqual(self.demo.answer(invalid, "JPS")["reason"], "invalid_question")
        self.assertEqual(self.demo.answer("Water?", "Other")["reason"], "invalid_provider")
        with self.assertRaises(ValueError):
            EidoBackend([], threshold=float("nan"))
        with self.assertRaises(ValueError):
            EidoBackend([], mode="other")
        with patch.object(EidoBackend, "from_registry", side_effect=FileNotFoundError("private path")):
            response = answer_question("Water?", "NWC")
            self.assertEqual(response["reason"], "knowledge_base_unavailable")
            self.assertNotIn("private path", response["answer"])
