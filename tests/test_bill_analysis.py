import unittest
from decimal import Decimal
from unittest.mock import patch

import pymupdf

from config import MAX_BILL_PDF_PAGES, MAX_BILL_TEXT_LENGTH, MAX_BILL_UPLOAD_MB
from modules.bill_analysis import Money, analyze_bill, answer_bill_question
from modules.bill_document import BillError, extract_bill_lines


PROVIDER_FIXTURES = {
    "JPS": ("Jamaica Public Service Company Limited", "Electricity consumption: 152.5 kWh", "electricity_usage", "152.5 kWh"),
    "NWC": ("National Water Commission", "Water consumption: 12 m3", "water_usage", "12 m3"),
    "Flow": ("Flow Jamaica", "Internet package: Fibre 100 Mbps", "package", "Fibre 100 Mbps"),
    "Digicel": ("Digicel (Jamaica) Limited", "Data usage: 8.25 GB", "data_usage", "8.25 GB"),
}


def bill_text(provider, amount="125.30"):
    issuer, field, *_ = PROVIDER_FIXTURES[provider]
    return f"{issuer}\n\n{field}\nTotal Amount Due: JMD {amount}\n"


def pdf_bytes(text="", *, pages=1, protected=False, image_only=False):
    with pymupdf.open() as document:
        for _ in range(pages):
            page = document.new_page()
            if text:
                page.insert_text((50, 50), text)
            if image_only:
                pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 10, 10), 0)
                pixmap.clear_with(255)
                page.insert_image((50, 50, 60, 60), pixmap=pixmap)
        if protected:
            return document.tobytes(
                encryption=pymupdf.PDF_ENCRYPT_AES_256,
                owner_pw="synthetic-owner", user_pw="synthetic-reader",
            )
        return document.tobytes()


class TestBillDocument(unittest.TestCase):
    def test_txt_bom_and_original_line_positions(self):
        lines = extract_bill_lines("test.TXT", b"\xef\xbb\xbfJPS\r\n\r\nTaxes: JMD 28.50")
        self.assertEqual([line.location for line in lines], ["TXT line 1", "TXT line 3"])
        self.assertEqual(lines[1].text, "Taxes: JMD 28.50")

    def test_pdf_keeps_page_positions(self):
        lines = extract_bill_lines("bill.PDF", pdf_bytes("NWC", pages=2))
        self.assertEqual([line.location for line in lines], ["PDF page 1, line 1", "PDF page 2, line 1"])

    def test_invalid_content_and_formats(self):
        for filename, content, error in [
            ("bill.doc", b"test", "PDF or UTF-8 TXT"),
            ("bill.txt", b"", "empty"),
            ("bill.txt", b" \r\n\t", "no readable text"),
            ("bill.txt", b"\xff", "as UTF-8"),
            ("bill.txt", b"abc\0def", "control characters"),
            ("bill.txt", b"%PDF-test", "PDF data"),
            ("bill.pdf", b"NWC", "valid PDF header"),
            ("bill.pdf", b"%PDF-corrupt", "could not be read"),
        ]:
            with self.subTest(filename=filename, error=error):
                with self.assertRaisesRegex(BillError, error):
                    extract_bill_lines(filename, content)

    def test_password_and_image_only_feedback(self):
        with self.assertRaisesRegex(BillError, "password-protected"):
            extract_bill_lines("bill.pdf", pdf_bytes("JPS", protected=True))
        with self.assertRaisesRegex(BillError, "no readable text"):
            extract_bill_lines("bill.pdf", pdf_bytes(image_only=True))

    def test_upload_page_and_text_limits(self):
        with self.assertRaisesRegex(BillError, "no larger than"):
            extract_bill_lines("bill.txt", b"1" * (MAX_BILL_UPLOAD_MB * 1024 * 1024 + 1))
        with self.assertRaisesRegex(BillError, "at most"):
            extract_bill_lines("bill.pdf", pdf_bytes("JPS", pages=MAX_BILL_PDF_PAGES + 1))
        with self.assertRaisesRegex(BillError, "too much text"):
            extract_bill_lines("bill.txt", b"1" * (MAX_BILL_TEXT_LENGTH + 1))


class TestBillAnalysis(unittest.TestCase):
    def test_all_issuers_and_formats(self):
        for provider, (_, _, key, expected) in PROVIDER_FIXTURES.items():
            for ext, data in [("txt", bill_text(provider).encode()), ("pdf", pdf_bytes(bill_text(provider)))]:
                with self.subTest(provider=provider, extension=ext):
                    bill = analyze_bill(f"unrelated-filename.{ext}", data, provider)
                    self.assertEqual(bill.provider, provider.upper())
                    self.assertEqual(bill.fields[key].display, expected)
                    self.assertEqual(bill.fields["amount_due"].value, Money(Decimal("125.30"), "JMD"))
                    self.assertIn("TXT line" if ext == "txt" else "PDF page", bill.fields[key].evidence[0].location)

    def test_mismatch_and_ambiguous_issuer(self):
        with self.assertRaisesRegex(BillError, "from NWC"):
            analyze_bill("JPS.txt", bill_text("NWC").encode(), "JPS")
        for text in ["Total amount due: JMD 300", "JPS\nNWC\nAmount due: JMD 300", "I paid Digicel on Tuesday."]:
            with self.subTest(text=text):
                with self.assertRaisesRegex(BillError, "not be identified confidently"):
                    analyze_bill("JPS.txt", text.encode(), "JPS")

    def test_common_labels_and_evidence_are_distinct(self):
        bill = analyze_bill("bill.txt", b"""JPS
Billing period: 1 November 2026 to 30 November 2026
Previous balance: JMD 2,000.00
Current charges: JMD 450.15
Payments received: JMD 500.00
Credits applied: JMD 80.10 CR
Outstanding balance: JMD 550.00
Payment due date:
15 December 2026
Amount due: JMD 600.25
Taxes: JMD 32.75
Service fees: JMD 12.80
Electricity charges: JMD 42.50
Fuel adjustment: JMD 14.30
Late fee: JMD 2.50
""", "JPS")
        expected = {
            "billing_period": "2026-11-01 to 2026-11-30", "previous_balance": "JMD 2,000.00",
            "current_charges": "JMD 450.15", "payments": "JMD 500.00", "credits": "JMD -80.10",
            "outstanding_balance": "JMD 550.00", "due_date": "2026-12-15", "amount_due": "JMD 600.25",
            "tax": "JMD 32.75", "service_fees": "JMD 12.80", "electricity_charges": "JMD 42.50",
            "fuel_charge": "JMD 14.30", "late_fee": "JMD 2.50",
        }
        self.assertEqual({key: bill.fields[key].display for key in expected}, expected)
        self.assertEqual(bill.fields["due_date"].evidence[0].location, "TXT line 8 and line 9")

    def test_missing_conflicting_and_invalid_fields_do_not_guess(self):
        bill = analyze_bill("bill.txt", b"""NWC
Current charges: JMD 90.10
Total current charges: JMD 80.50
Due date: 01/02/2026
Amount due: $ 120.15
Outstanding balance: JMD 42.555
Water charge: JMD 20.00
Sewerage charge: JMD 10.00
""", "NWC")
        self.assertEqual(bill.fields["previous_balance"].status, "missing")
        for key in ["current_charges", "due_date", "outstanding_balance"]:
            self.assertEqual(bill.fields[key].status, "ambiguous")
            self.assertEqual(bill.fields[key].evidence, ())
        self.assertEqual(bill.fields["amount_due"].display, "$ 120.15")
        self.assertEqual(bill.fields["sewerage"].display, "JMD 10.00")
        self.assertEqual(answer_bill_question("What are the current charges?", bill).kind, "Unavailable")

    def test_bill_questions_use_extracted_fields_and_ranked_excerpts(self):
        bill = analyze_bill("bill.txt", b"""JPS
Total amount due: JMD 48.65
Payment due date: 2026-12-18
Fuel charge: JMD 12.15
Electricity consumption: 17.50 kWh
""", "JPS")
        for question, expected in [
            ("What do I owe?", "JMD 48.65"),
            ("When is the bill due?", "2026-12-18"),
            ("When is the payment due?", "2026-12-18"),
            ("How much electricity did I use?", "17.50 kWh"),
        ]:
            answer = answer_bill_question(question, bill)
            self.assertEqual(answer.kind, "Extracted from uploaded bill")
            self.assertIn(expected, answer.text)
            self.assertTrue(answer.evidence)
        answer = answer_bill_question("Show me the fuel charge on this bill", bill)
        self.assertEqual(answer.kind, "From uploaded bill")
        self.assertIn("JMD 12.15", answer.text)
        self.assertEqual(answer.evidence[0].location, "TXT line 4")
        for question in [
            "Show tomorrow's weather", "How much will I owe next month?",
            "When is the fuel charge?", "What is the fuel charge rate on this bill?",
        ]:
            answer = answer_bill_question(question, bill)
            self.assertEqual(answer.kind, "Unavailable")
            self.assertEqual(answer.evidence, ())

    def test_decimal_calculation_only_for_compatible_explicit_values(self):
        question = "Add taxes and service fees."
        bill = analyze_bill("bill.txt", b"Flow\nTax: JMD 0.10\nService fees: JMD 0.20\n", "Flow")
        answer = answer_bill_question(question, bill)
        self.assertEqual(answer.kind, "Calculated")
        self.assertIn("JMD 0.30", answer.text)
        self.assertEqual(len(answer.evidence), 2)
        for values in [b"Tax: JMD 0.10\nService fees: USD 0.20", b"Tax: $0.10\nService fees: $0.20", b"Tax: JMD 0.10"]:
            with self.subTest(values=values):
                bill = analyze_bill("bill.txt", b"Flow\n" + values, "Flow")
                self.assertEqual(answer_bill_question(question, bill).kind, "Unavailable")

    def test_personal_fields_have_no_index_or_display_evidence(self):
        bill = analyze_bill("private.txt", b"""Digicel
Account number: 1234567890
Customer: Fictional Person
Email: example@example.invalid
Address: 11 Fictional Road
Package: Fictional Person
Subscription fee: JMD 90.00
""", "Digicel")
        self.assertEqual(bill.fields["package"].status, "ambiguous")
        excerpts = " ".join(source.excerpt for item in bill.fields.values() for source in item.evidence)
        for value in ["1234567890", "Fictional Person", "example@example.invalid", "Fictional Road"]:
            self.assertNotIn(value, excerpts)
        self.assertFalse(bill.index.retrieve("Fictional Person", "DIGICEL"))
        self.assertFalse(answer_bill_question("What is the account number?", bill).evidence)
        self.assertTrue(answer_bill_question("What are the subscription charges?", bill).evidence)

    def test_policy_uses_only_production_public_retrieval(self):
        bill = analyze_bill("bill.txt", bill_text("JPS").encode(), "JPS")
        question = "What is the disconnection policy?"
        approved = {
            "title": "Synthetic guide", "filename": "policy.txt", "page": 2, "passage_id": "source-2",
            "source_url": None, "evidence": "The disconnection policy is documented here.",
        }
        with patch("modules.bill_analysis.answer_question", return_value={"answer": "Approved evidence", "sources": [approved]}) as public:
            answer = answer_bill_question(question, bill)
        public.assert_called_once_with(question, "JPS", mode="production")
        self.assertEqual(answer.kind, "Approved public provider documents")
        self.assertIn("page 2", answer.evidence[0].location)
        with patch("modules.bill_analysis.answer_question", return_value={"answer": "Unavailable", "sources": []}) as public:
            answer = answer_bill_question("What is a fuel charge?", bill)
        public.assert_called_once_with("What is a fuel charge?", "JPS", mode="production")
        self.assertEqual(answer.kind, "Public evidence unavailable")
