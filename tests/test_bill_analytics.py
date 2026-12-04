import unittest
from decimal import Decimal as D

from modules.bill_analysis import analyze_bill
from modules.bill_analytics import BillAnalytics, change, charges_for, histogram
from modules.bill_document import BillError
from modules.bill_history import add_history, snapshot
from test_bill_analysis import pdf_bytes


SECRET = b"synthetic-session-key"


def fixture(provider="JPS", month=6, *, account="QA-902410", amount="120.00", currency="JMD", usage="12 kWh", extra=""):
    days = {2: 28, 4: 30, 6: 30, 9: 30, 11: 30}.get(month, 31)
    usage_label = {"JPS": "Electricity consumption", "NWC": "Water consumption", "Digicel": "Data usage"}.get(provider)
    lines = [
        provider, f"Account number: {account}",
        f"Billing period: 2026-{month:02d}-01 to 2026-{month:02d}-{days}",
        f"Bill date: 2026-{month:02d}-{days}",
        f"Total amount due: {currency} {amount}",
        f"Current charges: {currency} {amount}",
        f"{usage_label}: {usage}" if usage_label else "",
        extra,
    ]
    return "\n".join(lines)


def record(*args, **kwargs):
    text = fixture(*args, **kwargs)
    return snapshot(analyze_bill("synthetic.txt", text.encode(), text.splitlines()[0], comparison_key=SECRET))


class TestAnalytics(unittest.TestCase):
    def test_account_identifiers_stay_out_of_pdf_txt_evidence(self):
        original = fixture()
        bills = [
            analyze_bill("demo.txt", original.encode(), "JPS", comparison_key=SECRET),
            analyze_bill("demo.pdf", pdf_bytes(original), "JPS", comparison_key=SECRET),
        ]
        self.assertEqual(bills[0].identity, bills[1].identity)
        self.assertTrue(bills[0].identity)
        for bill in bills:
            self.assertNotIn("902410", repr(bill))
            for item in bill.fields.values():
                self.assertNotIn("902410", str(item.display))
                self.assertFalse(any("902410" in source.excerpt for source in item.evidence))
        self.assertNotEqual(bills[0].identity, analyze_bill("demo.txt", original.encode(), "JPS", comparison_key=b"another").identity)
        self.assertEqual(bills[0].fields["bill_date"].display, "2026-06-30")

    def test_history_validation_and_atomic_replacement(self):
        current = record()
        prior = record(month=5)
        self.assertEqual(add_history([], current, prior), [prior])
        replacement = record(month=5, amount="250")
        self.assertEqual(add_history([prior], current, replacement, replace_period=prior.period), [replacement])
        for candidate, error in [
            (prior, "already present"),
            (record(month=4, account="QA-123456"), "identifiers do not match"),
            (record(month=4, currency="USD"), "same single confirmed currency"),
            (record(month=4, currency="$"), "same single confirmed currency"),
            (record(month=4, extra="Service ID: SERVICE123"), "identifiers do not match"),
            (record(month=7), "most recent"),
        ]:
            with self.subTest(error=error):
                with self.assertRaisesRegex(BillError, error):
                    add_history([prior], current, candidate)
        with self.assertRaisesRegex(BillError, "Consumption units"):
            add_history([], record("NWC", usage="21 m3"), record("NWC", 4, usage="21 L"))
        overlap = fixture(month=5).replace("2026-05-01", "2026-04-25")
        overlap_record = snapshot(analyze_bill("synthetic.txt", overlap.encode(), "JPS", comparison_key=SECRET))
        with self.assertRaisesRegex(BillError, "overlaps"):
            add_history([record(month=4)], current, overlap_record)

    def test_missing_and_ambiguous_private_identifiers(self):
        for account in ("", "QA-1234\nAccount ID: QA-9876"):
            with self.assertRaisesRegex(BillError, "clearly labelled"):
                add_history([], record(), record(month=5, account=account))

    def test_charge_breakdown_and_shares_are_currency_safe(self):
        bill = record(extra="""Electricity charges: JMD 90
Fuel charge: JMD 40
Fixed charge: JMD 20
Taxes: JMD 20
Late fee: JMD 20
Service fees: JMD 20
Installation fee: USD 40
Credits: JMD 5 CR
Payments: JMD 50""")
        charge_rows, adjustments, exclusions = charges_for(bill)
        self.assertEqual([row.label for row in charge_rows], ["Fuel charge", "Fixed charge", "Taxes", "Late fee", "Installation charge"])
        self.assertEqual(exclusions, ("Electricity charges", "Service fees"))
        self.assertEqual({row.label for row in adjustments}, {"Credits", "Payments"})
    def test_provider_specific_charge_lines(self):
        cases = [
            ("JPS", "Energy charge: JMD 20\nFuel charge: JMD 10", ("Electricity charges", "Fuel charge")),
            ("NWC", "Water charges: JMD 20\nSewerage charges: JMD 10", ("Water charges", "Sewerage charges")),
            ("Flow", "Subscription charges: JMD 20\nPackage charge: JMD 20", ("Subscription charges",)),
            ("Digicel", "Subscription charges: JMD 20\nData add-on charge: JMD 5\nRoaming charges: JMD 10", ("Subscription charges", "Data charge", "Roaming charge")),
        ]
        for provider, text, expected in cases:
            with self.subTest(provider=provider):
                self.assertEqual(tuple(item.label for item in charges_for(record(provider, extra=text))[0]), expected)

    def test_histogram_and_zero_baseline(self):
        values = list(map(D, [1, 2, 3, 4, 5]))
        self.assertEqual(change(D(30), D(0)), (D(30), None))
        self.assertEqual(change(D(25), D(20)), (D(5), D(25)))
        self.assertFalse(histogram(values[:4]))
        self.assertEqual([(item.lower, item.upper, item.count) for item in histogram(values)], [(1, 3, 2), (3, 5, 3)])
        self.assertEqual(histogram([D(2)] * 5)[0].count, 5)

    def test_trends_compare_actual_periods_and_normalize_usage(self):
        current = record(month=6, usage="30 kWh")
        history = [record(month=2, usage="28 kWh"), record(month=4, usage="30 kWh")]
        model = BillAnalytics.from_history(current, history)
        points = model.series("electricity_usage", normalized=True)
        self.assertEqual([point.period.end.month for point in points], [2, 4, 6])
        self.assertTrue(all(point.unit == "kWh/day" and point.value == D(1) for point in points))
        self.assertEqual(len(model.series("amount_due")), 3)
        self.assertEqual(model.comparison("electricity_usage")[-1].value, D(1))
