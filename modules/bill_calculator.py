"""Calculate a fictional sample bill using decimal currency arithmetic."""

import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from config import PROJECT_ROOT


CENT = Decimal("0.01")
MAX_DEMO_USAGE_KWH = 1_000_000


def nonnegative_decimal(value):
    try:
        number = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError("Enter a finite, non-negative number.") from error
    if not number.is_finite() or number < 0:
        raise ValueError("Enter a finite, non-negative number.")
    return number


@dataclass(frozen=True)
class BillAmounts:
    energy_charge: Decimal
    fixed_charge: Decimal
    subtotal: Decimal
    tax: Decimal
    total: Decimal


@dataclass(frozen=True)
class SampleBill:
    usage_kwh: Decimal
    energy_rate: Decimal
    fixed_charge: Decimal
    tax_rate: Decimal

    @classmethod
    def load(cls, path=PROJECT_ROOT / "data/demo/sample_jps_bill.json"):
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
        if data["fictional"] is not True or data["currency"] != "JMD":
            raise ValueError("The sample must be identified as a fictional JMD bill.")
        sample = cls(
            usage_kwh=nonnegative_decimal(data["usage_kwh"]),
            energy_rate=nonnegative_decimal(data["energy_rate"]),
            fixed_charge=nonnegative_decimal(data["fixed_charge"]),
            tax_rate=nonnegative_decimal(data["tax_rate"]),
        )
        if sample.tax_rate > 1 or sample.usage_kwh > MAX_DEMO_USAGE_KWH:
            raise ValueError("The sample tax rate or usage is out of range.")
        return sample

    def calculate(self, usage_kwh):
        usage = nonnegative_decimal(usage_kwh)
        if usage > MAX_DEMO_USAGE_KWH:
            raise ValueError(f"Usage must be at most {MAX_DEMO_USAGE_KWH:,} kWh.")
        energy = (usage * self.energy_rate).quantize(CENT, rounding=ROUND_HALF_UP)
        fixed = self.fixed_charge.quantize(CENT, rounding=ROUND_HALF_UP)
        subtotal = energy + fixed
        tax = (subtotal * self.tax_rate).quantize(CENT, rounding=ROUND_HALF_UP)
        return BillAmounts(energy, fixed, subtotal, tax, subtotal + tax)
