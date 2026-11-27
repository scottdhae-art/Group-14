import unittest
from decimal import Decimal

from modules.bill_calculator import MAX_DEMO_USAGE_KWH, BillAmounts, SampleBill


class TestSampleBill(unittest.TestCase):
    def setUp(self):
        self.sample = SampleBill.load()

    def test_frozen_sample_amounts(self):
        actual = self.sample.calculate(self.sample.usage_kwh)
        expected = BillAmounts(*(Decimal(value) for value in ("3750", "300", "4050", "405", "4455")))
        self.assertEqual(actual, expected)

    def test_adjustable_zero_and_fractional_usage(self):
        self.assertEqual(self.sample.calculate(0).total, Decimal("330.00"))
        self.assertEqual(self.sample.calculate("0.005").energy_charge, Decimal("0.13"))
        self.assertEqual(self.sample.calculate("0.18").tax, Decimal("30.45"))
        self.assertEqual(self.sample.calculate(200).total, Decimal("5830.00"))

    def test_invalid_usage(self):
        for invalid in (None, True, -1, "unknown", "NaN", "inf", MAX_DEMO_USAGE_KWH + 1):
            with self.subTest(usage=invalid), self.assertRaises(ValueError):
                self.sample.calculate(invalid)
