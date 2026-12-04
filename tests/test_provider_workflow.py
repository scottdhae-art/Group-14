import unittest
from unittest.mock import patch

from streamlit.runtime.memory_uploaded_file_manager import MemoryUploadedFileManager
from streamlit.testing.v1 import AppTest

from config import PROJECT_ROOT
from test_bill_analysis import bill_text, pdf_bytes


PROVIDERS = ("JPS", "NWC", "Flow", "Digicel")
STATE_KEY = "eido_active_bill"


class TestProviderWorkflow(unittest.TestCase):
    def setUp(self):
        mode = patch.dict("os.environ", {"EIDO_MODE": "demo"})
        mode.start()
        self.addCleanup(mode.stop)

    def app(self, provider=None):
        app = AppTest.from_file(PROJECT_ROOT / "app.py", default_timeout=15)
        if provider:
            app.query_params["provider"] = provider
        app.run()
        self.assertFalse(app.exception)
        return app

    def upload(self, app, provider, extension="txt", amount="125.30"):
        text = bill_text(provider, amount)
        data = pdf_bytes(text) if extension == "pdf" else text.encode()
        mime = "application/pdf" if extension == "pdf" else "text/plain"
        app.file_uploader[0].set_value([(f"synthetic.{extension}", data, mime)]).run()
        self.assertFalse(app.exception)

    def ask_bill(self, app, question):
        bill_question = next(item for item in app.chat_input if item.placeholder == "Ask about this bill")
        bill_question.set_value(question).run()
        self.assertFalse(app.exception)

    def test_home_keeps_four_provider_links_and_no_sidebar_items(self):
        app = self.app()
        self.assertFalse(app.sidebar.button)
        for provider in PROVIDERS:
            self.assertTrue(any(f"?provider={provider}" in html.value for html in app.get("html")))

    def test_each_direct_url_and_home_sidebar_button(self):
        for provider in PROVIDERS:
            with self.subTest(provider=provider):
                app = self.app(provider)
                self.assertEqual([button.label for button in app.sidebar.button], ["Home", *PROVIDERS])
                self.assertEqual(app.sidebar.button(key=f"nav_{provider}").proto.type, "primary")
                self.assertNotIn("Contact", [button.label for button in app.button])
                self.assertNotIn("Support", [button.label for button in app.button])
                self.assertEqual(len(app.get("popover")), 1, "Only the original chat popover should remain")
                app.sidebar.button(key=f"{provider}_home").click().run()
                self.assertFalse(app.exception)
                self.assertNotIn("provider", app.query_params)
                self.assertFalse(app.file_uploader)
                self.assertFalse(app.sidebar.button)

    def test_sidebar_navigates_and_reselect_is_stable(self):
        app = self.app("JPS")
        for provider in ("NWC", "Flow", "Digicel", "JPS", "JPS"):
            with self.subTest(provider=provider):
                app.sidebar.button(key=f"nav_{provider}").click().run()
                self.assertFalse(app.exception)
                self.assertEqual(app.query_params["provider"], provider)
                self.assertEqual(app.sidebar.button(key=f"nav_{provider}").proto.type, "primary")
                self.assertEqual(app.file_uploader[0].label, f"Upload a {provider} bill")

    def test_all_provider_pages_accept_both_formats(self):
        for provider in PROVIDERS:
            with self.subTest(provider=provider):
                app = self.app(provider)
                for extension in ("txt", "pdf"):
                    self.upload(app, provider, extension)
                    self.assertEqual(app.success[0].value, f"Issuer identified as {provider.upper()}.")
                    self.assertTrue(app.table)
                    self.assertTrue(any("TXT line" in text.value if extension == "txt" else "PDF page" in text.value for text in app.text))
                    self.ask_bill(app, "What is the total amount due?")
                    self.assertTrue(any("JMD 125.30" in item.value for item in app.text))
                    self.assertTrue(any(item.label == "Bill answer sources" for item in app.expander))

    def test_replacement_clear_and_invalid_upload_remove_all_derived_state(self):
        app = self.app("JPS")
        self.upload(app, "JPS", amount="543.21")
        self.ask_bill(app, "What is the total amount due?")
        self.assertEqual(len(app.session_state[STATE_KEY]["answers"]), 1)
        self.upload(app, "JPS", amount="456.78")
        self.assertEqual(app.session_state[STATE_KEY]["answers"], [])
        self.assertFalse(any("543.21" in item.value for item in app.text))
        self.upload(app, "NWC")
        self.assertIn("from NWC", app.warning[0].value)
        self.assertEqual(set(app.session_state[STATE_KEY]), {"error"})
        self.assertFalse(app.table)
        app.button(key="clear_bill_JPS_demo").click().run()
        self.assertNotIn(STATE_KEY, app.session_state)
        self.assertIsNone(app.file_uploader[0].value)
        self.assertFalse(app.warning)

    def test_switching_home_and_independent_sessions_clear_private_data(self):
        first = self.app("Flow")
        self.upload(first, "Flow", amount="987.65")
        self.ask_bill(first, "What is the total amount due?")
        second = self.app("Flow")
        self.assertNotIn(STATE_KEY, second.session_state)
        self.assertFalse(any("987.65" in item.value for item in second.text))

        old_upload_key = first.file_uploader[0].key
        first.sidebar.button(key="nav_NWC").click().run()
        self.assertNotIn(STATE_KEY, first.session_state)
        self.assertNotIn(old_upload_key, first.session_state)
        self.assertFalse(any("987.65" in item.value for item in first.text))
        first.sidebar.button(key="nav_Flow").click().run()
        self.assertIsNone(first.file_uploader[0].value)
        self.upload(first, "Flow")
        first.sidebar.button(key="Flow_home").click().run()
        self.assertNotIn(STATE_KEY, first.session_state)
        first.query_params["provider"] = "Flow"
        first.run()
        self.assertIsNone(first.file_uploader[0].value)

    def test_clear_releases_original_upload_buffer(self):
        app = self.app("JPS")
        self.upload(app, "JPS")
        file_id = app.session_state["eido_bill_upload_id"]
        original = MemoryUploadedFileManager.remove_file
        with patch.object(MemoryUploadedFileManager, "remove_file", autospec=True, side_effect=original) as release:
            app.button(key="clear_bill_JPS_demo").click().run()
        self.assertFalse(app.exception)
        release.assert_called_once()
        manager, session_id, released = release.call_args.args
        self.assertEqual(released, file_id)
        self.assertEqual(manager.get_files(session_id, [file_id]), [])
        self.assertNotIn("eido_bill_upload_id", app.session_state)

    def test_refused_prompt_is_not_retained_and_real_account_help_stays_public(self):
        app = self.app("JPS")
        secret = "My account number is SYNTHETIC-127"
        app.chat_input[0].set_value(secret).run()
        history = app.session_state["JPS_demo_messages"]
        self.assertFalse(any("SYNTHETIC-127" in message["content"] for message in history))
        self.assertIn("official support channels", history[-1]["content"])
        self.upload(app, "JPS")
        self.ask_bill(app, secret)
        answers = app.session_state[STATE_KEY]["answers"]
        self.assertEqual(len(answers), 1)
        self.assertNotIn("SYNTHETIC-127", answers[0].text)
        self.assertIn("Personal identifiers", answers[0].text)
