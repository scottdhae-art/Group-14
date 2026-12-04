"""Shared dashboard views for validated bill analytics."""

import streamlit as st

from components.bill_charts import charge_bar, histogram_chart, trend_chart
from config import MIN_HISTOGRAM_OBSERVATIONS
from modules.bill_analytics import change, charges_for, format_value, histogram, percent_text
from modules.bill_history import CONFIRMED_CURRENCIES, USAGE_FIELDS, measured_value
from modules.bill_analysis import Money


TREND_KEY = "eido_bill_trend_measure"
NORMALIZE_KEY = "eido_bill_normalized_usage"
EVIDENCE_KEY = "eido_bill_evidence_period"


def reset_dashboard():
    for key in (TREND_KEY, NORMALIZE_KEY, EVIDENCE_KEY):
        st.session_state.pop(key, None)


def show_overview(analytics):
    fields = analytics.current.fields
    primary = (
        "amount_due", "current_charges", "previous_balance", "due_date", "billing_period", "bill_date",
        *USAGE_FIELDS, "tax", "service_fees", "payments", "credits", "outstanding_balance", "package",
    )
    available = [key for key in primary if key in fields and fields[key].status == "extracted"]
    if not available:
        st.info("No summary values could be validated for this bill. Check the supporting evidence for extraction status.")
        return
    with st.container(horizontal=True, wrap=True):
        for key in available:
            item = fields[key]
            pair = analytics.comparison(key) if key in {"amount_due", "current_charges", *USAGE_FIELDS} else None
            delta = None
            delta_description = None
            help_text = None
            if pair:
                previous, current = pair
                difference, percentage = change(current.value, previous.value)
                delta = f"{format_value(difference, current.unit)} ({percent_text(percentage)})"
                delta_description = f"Compared with {previous.period.label}"
                if current.unit.endswith("/day"):
                    help_text = "The card shows total usage. Its comparison uses average usage per day because billing periods differ in length."
            st.metric(
                item.label, item.display, delta=delta, delta_color="off", delta_description=delta_description,
                border=True, width=210, help=help_text,
            )


def show_breakdown(analytics):
    charted, adjustments, excluded = charges_for(analytics.current)
    if not charted:
        st.info("No individually validated charges are available to chart.")
    groups = {}
    for charge in charted:
        currency = charge.money.currency
        if currency not in CONFIRMED_CURRENCIES:
            currency = "$ (unconfirmed)" if currency == "$" else "Currency unspecified"
        groups.setdefault(currency, []).append(charge)
    for index, (currency, group) in enumerate(groups.items()):
        st.altair_chart(
            charge_bar(group, currency), width="stretch", key=f"bill_charge_bar_{index}",
            alt=f"Bar chart of validated charges in {currency}. Exact values are also in supporting evidence.",
        )
    if excluded:
        st.caption("These lines may include another charted charge: " + ", ".join(excluded) + ". Their values remain in Supporting Evidence.")
    if adjustments:
        st.table([{"Payment or adjustment": item.label, "Extracted amount": item.money.display()} for item in adjustments])


def show_trends(analytics, *, stored_count):
    if stored_count > len(analytics.history):
        st.caption(f"{len(analytics.history)} of {stored_count} saved bills match the active bill for comparison.")
    if not analytics.history:
        st.info(f"Add earlier comparable bills. The histogram needs {MIN_HISTOGRAM_OBSERVATIONS} validated observations.")
        return
    options = [key for key in ("amount_due", *USAGE_FIELDS) if len(analytics.series(key)) >= 2]
    if not options:
        st.info("Comparable bills are available, but no measure has at least two validated values.")
        return
    labels = {key: analytics.current.fields[key].label for key in options}
    key = st.selectbox("Historical measure", options, format_func=labels.__getitem__, key=TREND_KEY)
    normalize = st.checkbox(
        "Show average usage per day", value=analytics.unequal_periods, key=NORMALIZE_KEY,
    ) if key in USAGE_FIELDS else False
    points = analytics.series(key, normalized=normalize)
    st.altair_chart(
        trend_chart(points, labels[key]), width="stretch", key="bill_history_trend",
        alt=f"{labels[key]} across {len(points)} validated billing periods.",
    )
    if analytics.unequal_periods:
        st.caption("Billing periods differ in length. Hover over any observation to see its date range and duration.")
    st.caption("Only observed periods are plotted. Hover over a point for the exact value and billing period.")
    bins = histogram([point.value for point in points])
    if bins:
        st.altair_chart(
            histogram_chart(bins, labels[key], points[0].unit), width="stretch", key="bill_history_histogram",
            alt=f"Frequency distribution of {labels[key]} across {len(points)} validated observations.",
        )
        st.caption("Equal-width numerical intervals use floor of the square root of the sample size. The final interval includes the maximum.")
    else:
        st.info(f"A histogram needs {MIN_HISTOGRAM_OBSERVATIONS} comparable observations. This measure has {len(points)}.")



def show_evidence(analytics):
    with st.expander("View Supporting Bill Evidence"):
        labels = {0: "Active bill"}
        labels.update({index: record.period_label for index, record in enumerate(analytics.history, start=1)})
        selected = st.selectbox("Evidence for billing period", list(labels), format_func=labels.__getitem__, key=EVIDENCE_KEY)
        record = analytics.history[selected - 1] if selected else analytics.current
        rows = []
        for key, item in record.fields.items():
            value = measured_value(record, key)
            unit = item.value.currency if isinstance(item.value, Money) else value[1] if value else ""
            for source in item.evidence or (None,):
                rows.append({
                    "Period": record.period_label, "Field": item.label, "Value": item.display,
                    "Currency or unit": unit or "", "Status": item.status.capitalize(),
                    "Source": source.location if source else "", "Excerpt": source.excerpt if source else "",
                })
        st.table([{key: value for key, value in row.items() if key != "Excerpt"} for row in rows])
        for row in rows:
            if row["Excerpt"]:
                st.text(f"{row['Field']} · {row['Source']}\n{row['Excerpt']}")
        st.caption("The table shows extracted values and their locations. Calculated bill answers cite the fields used.")
