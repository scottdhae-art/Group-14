import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from config import PROJECT_ROOT


class TestStreamlitApp(unittest.TestCase):
    def open_app(self, provider=None):
        app = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=15)
        if provider:
            app.query_params["provider"] = provider
        app.run()
        self.assertFalse(app.exception)
        return app

    def test_home_and_provider_chat_with_citations_and_history_isolation(self):
        examples = {
            "JPS": ("How can I reduce electricity consumption?", "sample_jps_energy.txt"),
            "NWC": ("How can I conserve water?", "sample_nwc_water.txt"),
            "Flow": ("What can I check if my internet stops working?", "sample_flow_service.txt"),
            "Digicel": ("How do I troubleshoot mobile data problems?", "sample_digicel_service.txt"),
        }
        with patch.dict("os.environ", {"EIDO_MODE": "demo"}):
            app = self.open_app()
            self.assertIn("fictional", app.info[0].value)
            for provider, (question, filename) in examples.items():
                with self.subTest(provider=provider):
                    app.query_params["provider"] = provider
                    app.run()
                    self.assertFalse(app.exception)
                    self.assertEqual(len(app.chat_message), 1)
                    app.chat_input[0].set_value(question).run()
                    self.assertFalse(app.exception)
                    self.assertEqual(len(app.chat_message), 3)
                    self.assertTrue(any("Fictional demonstration content" in item.value for item in app.markdown))
                    self.assertTrue(any(filename in item.value for item in app.text))
            app.query_params["provider"] = "JPS"
            app.run()
            self.assertEqual(len(app.chat_message), 3)
            app.button(key="JPS_clear").click().run()
            self.assertEqual(len(app.chat_message), 0)
            app.button(key="JPS_home").click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.chat_input)

    def test_demo_refusal_and_interactive_jps_bill(self):
        with patch.dict("os.environ", {"EIDO_MODE": "demo"}):
            app = self.open_app("JPS")
            self.assertEqual(app.metric[0].value, "JMD 4,455.00")
            app.number_input(key="jps_sample_usage").set_value(200.0).run()
            self.assertEqual(app.metric[0].value, "JMD 5,830.00")
            app.chat_input[0].set_value("What is my current bill balance?").run()
            self.assertFalse(app.exception)
            self.assertTrue(any("official support channels" in item.value for item in app.markdown))
            self.assertFalse(any(expander.label == "Sources" for expander in app.expander))

    def test_production_hides_fictional_bill_and_refuses_without_approved_sources(self):
        with patch.dict("os.environ", {"EIDO_MODE": "production"}):
            app = self.open_app("JPS")
            self.assertFalse(app.number_input)
            app.chat_input[0].set_value("How can I reduce electricity consumption?").run()
            self.assertFalse(app.exception)
            self.assertTrue(any("no eligible sources" in item.value for item in app.markdown))
            self.assertFalse(any("Fictional demonstration content" in item.value for item in app.markdown))
