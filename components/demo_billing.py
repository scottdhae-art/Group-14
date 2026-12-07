"""Optional fictional charts for the classroom demonstration."""

import streamlit as st

from components.bill_charts import histogram_chart, trend_chart
from modules.bill_analytics import Observation, histogram
from modules.demo_billing import load_demo_bills


def show_demo_billing():
    if not st.toggle("Show fictional JPS usage and bills", key="eido_demo_billing"):
        return
    st.caption("Fictional classroom data. These amounts and payment statuses are simulated.")
    try:
        bills = load_demo_bills()
    except (OSError, ValueError, KeyError, TypeError):
        st.info("The fictional series could not be loaded.")
        return
    if len(bills) < 2:
        st.info("Add more fictional observations to show a trend.")
        return
    usage = tuple(Observation(bill.period, bill.usage, "kWh") for bill in bills)
    amounts = tuple(Observation(bill.period, bill.amount, "JMD") for bill in bills)
    st.altair_chart(trend_chart(usage, "Fictional electricity usage"), width="stretch", key="demo_usage")
    st.altair_chart(trend_chart(amounts, "Fictional bill amount"), width="stretch", key="demo_amounts")
    bins = histogram([bill.amount for bill in bills])
    if bins:
        st.altair_chart(histogram_chart(bins, "Fictional bill amount", "JMD"), width="stretch", key="demo_histogram")
    st.table([{"Month": bill.period.start.strftime("%Y-%m"), "Fictional payment status": bill.status} for bill in bills])
