import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from config import PROJECT_ROOT
from modules.backend import EidoBackend, answer_utility_question
from modules.bill_analysis import analyze_bill, answer_bill_question
from modules.demo_billing import load_demo_bills
from test_bill_analytics import fixture


class TestScopeRouting(unittest.TestCase):
    def test_urgent_paraphrases_bypass_document_loading(self):
        with patch.object(EidoBackend, "from_registry") as loader:
            for prompt in (
                "A power line fell across the road",
                "There are sparks coming from the meter",
                "An exposed wire is hanging across the street",
                "Someone got an electric shock at the transformer",
                "A utility pole is on fire and my account number is TEST-12345678",
            ):
                with self.subTest(prompt=prompt):
                    answer = answer_utility_question(prompt, "NWC")
                    self.assertEqual(answer["reason"], "urgent_safety")
                    self.assertIn("110", answer["answer"])
                    self.assertIn("Stay away", answer["answer"])
                    self.assertNotIn("TEST-12345678", str(answer))
                    self.assertTrue(any("jfb.gov.jm" in ref["url"] for ref in answer["referrals"]))
            loader.assert_not_called()

    def test_live_restoration_and_disputes_refer_to_human_support(self):
        with patch.object(EidoBackend, "from_registry") as loader:
            restoration = answer_utility_question("When will my internet come back?", "Flow")
            dispute = answer_utility_question("I was charged twice for this bill", "Digicel")
            self.assertEqual(restoration["reason"], "live_status")
            self.assertIn("no live restoration estimate", restoration["answer"])
            self.assertEqual(dispute["reason"], "human_support")
            self.assertTrue(restoration["referrals"] and dispute["referrals"])
            loader.assert_not_called()

    def test_private_bill_safety_uses_same_guard(self):
        bill = analyze_bill("sample.txt", b"JPS\nAmount due: JMD 100", "JPS")
        answer = answer_bill_question("A downed wire is near my house", bill)
        self.assertEqual(answer.kind, "Urgent safety guidance")
        self.assertIn("110", answer.text)
        self.assertFalse(answer.evidence)
        self.assertTrue(answer.referrals)

    def test_demo_fallback_independent_of_tfidf_and_never_used_in_production(self):
        with patch("modules.backend.ProviderIndex", side_effect=RuntimeError("TF-IDF unavailable")):
            query = "How can I conserve water?"
            ordinary = answer_utility_question(query, "NWC", mode="demo")
            fallback = answer_utility_question(query, "NWC", mode="demo", keyword=True)
            self.assertEqual(ordinary["reason"], "knowledge_base_unavailable")
            self.assertTrue(fallback["found"])
            self.assertIn("partial demonstration", fallback["answer"])
            self.assertEqual(fallback["sources"][0]["approval_status"], "test_only")
        production = answer_utility_question(query, "NWC", mode="production", keyword=True)
        self.assertFalse(production["found"])
        self.assertFalse(production["sources"])

    def test_provider_scope_and_home_inference_never_leak_sources(self):
        mismatch = answer_utility_question("How do I report a Flow outage?", "NWC", mode="demo")
        self.assertEqual(mismatch["reason"], "provider_scope")
        self.assertFalse(mismatch["sources"])
        home = answer_utility_question("How can I conserve water?", mode="demo")
        self.assertTrue(home["found"])
        self.assertEqual({source["provider"] for source in home["sources"]}, {"NWC"})
        both = answer_utility_question("How can JPS and NWC reduce electricity consumption?", mode="demo")
        self.assertEqual(both["reason"], "partial_provider_evidence")
        self.assertEqual({source["provider"] for source in both["sources"]}, {"JPS"})
        self.assertEqual(answer_utility_question("Can it be fixed?", mode="demo")["reason"], "select_provider")

    def test_all_five_objectives_use_only_reviewed_scoped_sources(self):
        cases = [
            ("FLOW", "How can I pay a bill?", "Pay a bill in the sample office."),
            ("DIGICEL", "Report an outage", "Report an outage using this synthetic process."),
            ("JPS", "Reduce electricity consumption", "Reduce electricity consumption with this synthetic example."),
            ("NWC", "Hurricane preparation", "Hurricane preparation includes a fictional example in this test."),
            ("JPS", "Solar net billing", "Solar net billing is illustrated by this test fixture."),
            ("NWC", "Setup an account", "Setup an account through this synthetic office."),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = root / "registry.json"
            records = []
            for index, (provider, _, excerpt) in enumerate(cases):
                name = f"test-{index}.txt"
                folder = root / provider.lower()
                folder.mkdir(exist_ok=True)
                (folder / name).write_text(excerpt, encoding="utf-8")
                records.append({
                    "provider": provider, "document_id": f"SYNTH-{index}", "title": "Synthetic approval test",
                    "category": "test", "filename": name, "source_origin": "Test fixture", "version": "1",
                    "source_type": "official_public_document", "review_status": "reviewed", "approval_status": "approved",
                })
            registry.write_text(json.dumps({"documents": records}), encoding="utf-8")
            with patch("modules.backend.PRODUCTION_REGISTRY", registry), patch("modules.backend.PRODUCTION_CORPUS", root):
                for index, (provider, prompt, _) in enumerate(cases):
                    with self.subTest(prompt=prompt):
                        answer = answer_utility_question(prompt, provider)
                        self.assertTrue(answer["found"])
                        self.assertEqual(answer["sources"][0]["document_id"], f"SYNTH-{index}")
                        self.assertTrue(all(source["provider"] == provider for source in answer["sources"]))
                self.assertFalse(answer_utility_question("Solar net billing", "DIGICEL")["found"])
                records[4]["approval_status"] = "pending_review"
                registry.write_text(json.dumps({"documents": records}), encoding="utf-8")
                self.assertFalse(answer_utility_question("Solar net billing", "JPS")["found"])


class TestScopeApp(unittest.TestCase):
    def app(self, provider=None):
        app = AppTest.from_file(PROJECT_ROOT / "app.py", default_timeout=30)
        if provider:
            app.query_params["provider"] = provider
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_home_assistance_and_provider_suggestion_use_retrieval(self):
        with patch.dict("os.environ", {"EIDO_MODE": "demo"}):
            home = self.app()
            home.toggle(key="eido_home_support").set_value(True).run()
            home.chat_input[0].set_value("How can I conserve water?").run()
            self.assertFalse(home.exception)
            self.assertTrue(any("sample_nwc_water.txt" in item.value for item in home.text))
            jps = self.app("JPS")
            jps.selectbox(key="JPS_suggestion").select("Energy conservation").run()
            jps.button(key="JPS_ask_suggestion").click().run()
            self.assertFalse(jps.exception)
            self.assertTrue(any("sample_jps_energy.txt" in item.value for item in jps.text))

    def test_simulated_payment_variations_and_histogram_are_demo_only(self):
        records = load_demo_bills()
        self.assertEqual(len(records), 6)
        self.assertEqual({record.status for record in records}, {"Early", "On time", "Late", "Outstanding"})
        with patch.dict("os.environ", {"EIDO_MODE": "demo"}):
            app = self.app("JPS")
            app.toggle(key="eido_demo_billing").set_value(True).run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Fictional classroom data" in item.value for item in app.caption))
            self.assertEqual(len(app.get("vega_lite_chart")), 3)
        with patch.dict("os.environ", {"EIDO_MODE": "production"}):
            self.assertFalse(self.app("JPS").toggle)

    def test_primary_chart_updates_and_disappears_without_historical_bills(self):
        with patch.dict("os.environ", {"EIDO_MODE": "demo"}):
            app = self.app("JPS")
            for amount in ("73.10", "91.65"):
                text = fixture(extra=f"Energy charge: JMD {amount}")
                app.file_uploader[0].set_value([("synthetic.txt", text.encode(), "text/plain")]).run()
                self.assertFalse(app.exception)
                charts = app.get("vega_lite_chart")
                self.assertEqual(len(charts), 1)
                self.assertIn(amount, str(charts[0].proto))
                self.assertTrue(any("histogram needs 5" in item.value for item in app.info))
            app.button(key="clear_bill_JPS_demo").click().run()
            self.assertFalse(app.get("vega_lite_chart"))

    def test_private_histogram_appears_at_five_and_disappears_after_removal(self):
        with patch.dict("os.environ", {"EIDO_MODE": "demo"}):
            app = self.app("JPS")
            app.file_uploader[0].set_value([("active.txt", fixture().encode(), "text/plain")]).run()
            for month in (1, 2, 3, 4):
                earlier = fixture(month=month, amount=str(90 + month)).encode()
                app.file_uploader[1].set_value([("earlier.txt", earlier, "text/plain")]).run()
                app.button(key="store_historical_bill").click().run()
                self.assertFalse(app.exception)
            self.assertEqual(len(app.get("vega_lite_chart")), 2)
            history = app.session_state["eido_bill_history"]
            app.selectbox(key="eido_bill_history_selection").select(history[0].period).run()
            app.button(key="remove_historical_bill").click().run()
            self.assertEqual(len(app.get("vega_lite_chart")), 1)
