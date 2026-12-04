import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from components.bill_charts import charge_bar, histogram_chart, trend_chart
from config import PROJECT_ROOT
from modules.bill_analytics import BillAnalytics, charges_for, histogram
from test_bill_analysis import pdf_bytes
from test_bill_analytics import fixture, record


ACTIVE = "eido_active_bill"
HISTORY = "eido_bill_history"
PRIVATE_MATCH = "eido_bill_matching_secret"
CHARGES = "Energy charge: JMD 32.53\nFuel charge: JMD 15\nTaxes: JMD 22"


class TestChartData(unittest.TestCase):
    def setup_model(self):
        current = record(extra=CHARGES, amount="350.55")
        past = [record(month=month, amount=str(amount)) for month, amount in enumerate((80, 90, 95, 100, 105), 1)]
        return BillAnalytics.from_history(current, past)

    def test_chart_specs_use_exact_tooltips_and_numeric_intervals(self):
        model = self.setup_model()
        charted, _, _ = charges_for(model.current)
        bar = charge_bar(charted, "JMD").to_dict()
        self.assertEqual(bar["data"]["values"][0]["exact"], "JMD 32.53")
        self.assertEqual(bar["encoding"]["x"]["type"], "quantitative")
        points = model.series("amount_due")
        trend = trend_chart(points, "Amount due").to_dict()
        self.assertEqual(trend["data"]["values"][0]["end"], "2026-01-31")
        frequencies = histogram_chart(histogram([point.value for point in points]), "Amount due", "JMD").to_dict()
        self.assertEqual(frequencies["encoding"]["x"]["type"], "quantitative")
        self.assertEqual(frequencies["encoding"]["x2"]["field"], "upper")
        self.assertEqual(sum(row["count"] for row in frequencies["data"]["values"]), len(points))

class TestDashboardSession(unittest.TestCase):
    def app(self, provider="JPS"):
        app = AppTest.from_file(PROJECT_ROOT / "app.py", default_timeout=35)
        app.query_params["provider"] = provider
        app.run()
        self.assertFalse(app.exception)
        return app

    def setUp(self):
        mode = patch.dict("os.environ", {"EIDO_MODE": "demo"})
        mode.start()
        self.addCleanup(mode.stop)

    def upload(self, app, text, *, index=0, pdf=False):
        attachment = ("demo.pdf", pdf_bytes(text), "application/pdf") if pdf else ("demo.txt", text.encode(), "text/plain")
        app.file_uploader[index].set_value([attachment]).run()
        self.assertFalse(app.exception)

    def add(self, app, text, *, pdf=False):
        self.upload(app, text, index=1, pdf=pdf)
        app.button(key="store_historical_bill").click().run()
        self.assertFalse(app.exception)

    def test_dashboard_metrics_history_qa_and_independent_sessions(self):
        app = self.app()
        self.upload(app, fixture(amount="235.00", extra=CHARGES))
        self.assertTrue(any(item.label == "Total amount due" and item.value == "JMD 235.00" for item in app.metric))
        self.assertFalse(any(item.value in {"Not found", "Conflicting or unreadable values"} for item in app.metric))
        self.assertTrue(any(panel.label == "View Supporting Bill Evidence" for panel in app.expander))
        self.add(app, fixture(month=5, amount="100"), pdf=True)
        self.assertEqual(len(app.session_state[HISTORY]), 1)
        self.assertTrue(any(item.delta and "135.0%" in item.delta for item in app.metric if item.label == "Total amount due"))
        next(item for item in app.chat_input if item.placeholder == "Ask about this bill").set_value(
            "What is the amount due?"
        ).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("JMD 235.00" in item.value for item in app.text))
        independent = self.app()
        self.assertNotIn(HISTORY, independent.session_state)
        self.assertNotIn(PRIVATE_MATCH, independent.session_state)

    def test_replace_remove_clear_and_scope_changes_revoke_history_and_answers(self):
        app = self.app()
        self.upload(app, fixture())
        self.add(app, fixture(month=4))
        prior = app.session_state[HISTORY][0].period
        app.selectbox(key="eido_bill_history_selection").select(prior).run()
        self.add(app, fixture(month=4, amount="33.09"))
        self.assertEqual(app.session_state[HISTORY][0].fields["amount_due"].display, "JMD 33.09")
        next(item for item in app.chat_input if item.placeholder == "Ask about this bill").set_value(
            "What is the amount due?"
        ).run()
        app.selectbox(key="eido_bill_history_selection").select(prior).run()
        app.button(key="remove_historical_bill").click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.session_state[HISTORY])
        self.assertFalse(app.session_state[ACTIVE]["answers"])
        self.add(app, fixture(month=4))
        app.button(key="clear_all_bill_history").click().run()
        for key in (ACTIVE, HISTORY, PRIVATE_MATCH):
            self.assertNotIn(key, app.session_state)
        self.upload(app, fixture())
        self.add(app, fixture(month=4))
        app.sidebar.button(key="nav_NWC").click().run()
        self.assertNotIn(HISTORY, app.session_state)
        self.assertNotIn(PRIVATE_MATCH, app.session_state)
        self.assertFalse(app.exception)

    def test_home_releases_saved_and_pending_historical_uploads(self):
        app = self.app("NWC")
        self.upload(app, fixture("NWC", usage="10 m3"), pdf=True)
        self.add(app, fixture("NWC", 5, usage="9 m3"))
        self.upload(app, fixture("NWC", 4, usage="11 m3"), index=1)
        pending_key = app.file_uploader[1].key
        app.sidebar.button(key="NWC_home").click().run()
        self.assertFalse(app.exception)
        for key in (ACTIVE, HISTORY, PRIVATE_MATCH, "eido_historical_file", pending_key):
            self.assertNotIn(key, app.session_state)
