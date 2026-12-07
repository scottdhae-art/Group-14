"""Validated charge selection and lightweight historical comparisons."""

from dataclasses import dataclass
from decimal import Decimal
from math import isqrt
from config import (
    MAX_COMPARABLE_PERIOD_DAY_DIFFERENCE,
    MIN_HISTOGRAM_OBSERVATIONS,
)
from modules.bill_analysis import Money
from modules.bill_history import (
    CONFIRMED_CURRENCIES, USAGE_FIELDS, BillRecord, BillingPeriod, comparable_history, measured_value,
)


PROVIDER_CHARGES = {
    "JPS": ("electricity_charges", "fuel_charge", "fixed_charge"),
    "NWC": ("water_charges", "sewerage"),
    "FLOW": ("subscription", "package_charge"),
    "DIGICEL": ("subscription", "package_charge", "data_charge", "roaming"),
}
COMMON_CHARGES = ("tax", "service_fees", "late_fee", "installation", "equipment")
CHART_COLOURS = ("#C044FF", "#35C7CA")


@dataclass(frozen=True)
class Charge:
    label: str
    money: Money


@dataclass(frozen=True)
class Observation:
    period: BillingPeriod
    value: Decimal
    unit: str


@dataclass(frozen=True)
class HistogramBin:
    lower: Decimal
    upper: Decimal
    count: int


def format_value(value, unit):
    if unit in CONFIRMED_CURRENCIES:
        return f"{unit} {value:,.2f}"
    return f"{value:,.4f}".rstrip("0").rstrip(".") + f" {unit}"


def percent_text(value):
    return f"{value:+,.1f}%" if value is not None else "percentage unavailable"


def change(current, previous):
    difference = current - previous
    return difference, difference / abs(previous) * 100 if previous else None


def _excerpt_label(source):
    return source.excerpt.partition(":")[0].casefold()


def charges_for(record):
    """Pick clearly distinct charge lines. Keep credits and overlapping totals separate."""
    keys = (*PROVIDER_CHARGES[record.provider], *COMMON_CHARGES)
    fields = record.fields
    eligible = {key: fields[key] for key in keys if isinstance(fields[key].value, Money)}
    exclusions = set()
    if "electricity_charges" in eligible and {"fuel_charge", "fixed_charge"} & eligible.keys():
        if any(_excerpt_label(source) not in {"energy charge", "energy charges"} for source in eligible["electricity_charges"].evidence):
            exclusions.add("electricity_charges")
    if "subscription" in eligible and "package_charge" in eligible:
        exclusions.add("package_charge")
    if "data_charge" in eligible and {"subscription", "package_charge"} & eligible.keys():
        if any(_excerpt_label(source) in {"data charge", "data charges"} for source in eligible["data_charge"].evidence):
            exclusions.add("data_charge")
    if "service_fees" in eligible and {"fixed_charge", "subscription", "package_charge", "late_fee", "installation", "equipment"} & eligible.keys():
        exclusions.add("service_fees")

    charted = []
    adjustments = []
    for key in (*eligible, "credits", "discount", "payments"):
        item = fields[key]
        if not isinstance(item.value, Money):
            continue
        charge = Charge(item.label, item.value)
        if item.value.amount < 0 or key in {"credits", "discount", "payments"}:
            adjustments.append(charge)
        elif key not in exclusions:
            charted.append(charge)
    return tuple(charted), tuple(adjustments), tuple(fields[key].label for key in eligible if key in exclusions)


def histogram(values, minimum=MIN_HISTOGRAM_OBSERVATIONS):
    """Use floor(sqrt(n)) equal-width intervals with a closed final interval."""
    if len(values) < minimum:
        return ()
    low, high = min(values), max(values)
    if low == high:
        return (HistogramBin(low, high, len(values)),)
    bins = isqrt(len(values))
    width = (high - low) / bins
    counts = [0] * bins
    for value in values:
        counts[min(int((value - low) / width), bins - 1)] += 1
    return tuple(
        HistogramBin(low + width * index, low + width * (index + 1) if index + 1 < bins else high, count)
        for index, count in enumerate(counts)
    )


@dataclass(frozen=True)
class BillAnalytics:
    current: BillRecord
    history: tuple[BillRecord, ...]

    @classmethod
    def from_history(cls, current, records):
        return cls(current, comparable_history(current, records))

    @property
    def records(self):
        return (*self.history, self.current)

    @property
    def unequal_periods(self):
        return len({record.period.days for record in self.records if record.period}) > 1

    def series(self, key, *, normalized=False, similar_duration=False):
        """Use one known unit, retaining only real observations."""
        current_value = measured_value(self.current, key)
        unit = current_value[1] if current_value else None
        result = []
        for record in self.records:
            if not record.period:
                continue
            if similar_duration and key not in USAGE_FIELDS and (
                abs(record.period.days - self.current.period.days) > MAX_COMPARABLE_PERIOD_DAY_DIFFERENCE
            ):
                continue
            measured = measured_value(record, key)
            if not measured:
                continue
            value, observed_unit = measured
            unit = unit or observed_unit
            if observed_unit != unit:
                continue
            per_day = normalized and key in USAGE_FIELDS
            result.append(Observation(
                record.period, value / record.period.days if per_day else value,
                f"{unit}/day" if per_day else unit,
            ))
        return tuple(result)

    def comparison(self, key):
        observations = self.series(key, normalized=self.unequal_periods, similar_duration=True)
        if len(observations) >= 2 and observations[-1].period == self.current.period:
            return observations[-2], observations[-1]
        return None
