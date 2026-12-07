"""Altair charts backed by validated bill analytics."""

import altair as alt

from modules.bill_analytics import CHART_COLOURS, format_value


def charge_bar(charges, currency):
    rows = [
        {"category": charge.label, "amount": float(charge.money.amount), "exact": charge.money.display()}
        for charge in charges
    ]
    return alt.Chart(alt.Data(values=rows), title=f"Validated charges · {currency}").mark_bar(
        color=CHART_COLOURS[0], cornerRadiusEnd=4,
    ).encode(
        x=alt.X("amount:Q", title=f"Charge amount ({currency})"),
        y=alt.Y("category:N", title=None, sort="-x"),
        tooltip=[alt.Tooltip("category:N", title="Category"), alt.Tooltip("exact:N", title="Extracted amount")],
    ).properties(height=alt.Step(30))


def trend_chart(points, label):
    rows = [
        {
            "end": point.period.end.isoformat(), "period": point.period.label, "days": point.period.days,
            "value": float(point.value), "display": format_value(point.value, point.unit),
        }
        for point in points
    ]
    return alt.Chart(alt.Data(values=rows), title=f"{label} by billing period").mark_line(
        color=CHART_COLOURS[1], point=True,
    ).encode(
        x=alt.X("end:T", title="Billing period end", scale=alt.Scale(type="utc"), axis=alt.Axis(format="%b %Y")),
        y=alt.Y("value:Q", title=points[0].unit, scale=alt.Scale(zero=False)),
        tooltip=[
            alt.Tooltip("period:N", title="Billing period"), alt.Tooltip("days:Q", title="Days"),
            alt.Tooltip("display:N", title=label),
        ],
    ).properties(height=245)


def histogram_chart(bins, label, unit):
    rows = []
    for index, entry in enumerate(bins):
        last = index == len(bins) - 1
        rows.append({
            "lower": float(entry.lower), "upper": float(entry.upper), "count": entry.count,
            "interval": f"[{entry.lower:.6g}, {entry.upper:.6g}{']' if last else ')'} {unit}",
        })
    chart = alt.Chart(alt.Data(values=rows), title=f"Distribution of {label.lower()}").mark_bar(
        color=CHART_COLOURS[0], stroke="#312143", strokeWidth=1,
    ).encode(
        x=alt.X("lower:Q", title=f"{label} ({unit})", scale=alt.Scale(zero=False)),
        y=alt.Y("count:Q", title="Number of bills", axis=alt.Axis(tickMinStep=1)),
        tooltip=[alt.Tooltip("interval:N", title="Value interval"), alt.Tooltip("count:Q", title="Frequency")],
    ).properties(height=230)
    if bins[0].lower != bins[-1].upper:
        chart = chart.encode(x2="upper:Q")
    return chart
