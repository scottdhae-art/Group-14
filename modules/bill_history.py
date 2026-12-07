"""Comparable, session-local billing records without document bytes or public indexes."""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from config import MAX_HISTORICAL_BILLS
from modules.bill_analysis import BillField, Money
from modules.bill_document import BillError


USAGE_FIELDS = ("electricity_usage", "water_usage", "data_usage")
USAGE_UNIT_ALIASES = {
    "kwh": "kWh", "m³": "m³", "m3": "m³", "l": "L", "litre": "L", "litres": "L",
    "liter": "L", "liters": "L", "gal": "gal", "gallons": "gal", "mb": "MB", "gb": "GB", "tb": "TB",
}
CONFIRMED_CURRENCIES = {"JMD", "USD"}


@dataclass(frozen=True, order=True)
class BillingPeriod:
    start: date
    end: date

    @property
    def label(self):
        return f"{self.start.isoformat()} to {self.end.isoformat()}"

    @property
    def days(self):
        return (self.end - self.start).days + 1

    def overlaps(self, other):
        return self.start <= other.end and other.start <= self.end


@dataclass(frozen=True)
class BillRecord:
    provider: str
    fields: dict[str, BillField] = field(repr=False)
    identity: tuple[tuple[str, bytes], ...] = field(repr=False)
    period: BillingPeriod | None

    @property
    def period_label(self):
        return self.period.label if self.period else "Period unavailable"

    @property
    def currency(self):
        currencies = {
            item.value.currency for item in self.fields.values()
            if isinstance(item.value, Money) and item.value.currency in CONFIRMED_CURRENCIES
        }
        return next(iter(currencies)) if len(currencies) == 1 else None


def snapshot(bill):
    item = bill.fields["billing_period"]
    period = None
    if item.status == "extracted":
        start, end = map(date.fromisoformat, item.value.split(" to "))
        period = BillingPeriod(start, end)
    return BillRecord(bill.provider, bill.fields.copy(), bill.identity, period)


def measured_value(record, key):
    """Return an extracted numeric value and its confirmed currency or usage unit."""
    item = record.fields.get(key)
    if not item or item.status != "extracted":
        return None
    if isinstance(item.value, Money) and item.value.currency in CONFIRMED_CURRENCIES:
        return item.value.amount, item.value.currency
    if key in USAGE_FIELDS:
        amount, unit = item.value.split(" ", 1)
        return Decimal(amount.replace(",", "")), USAGE_UNIT_ALIASES[unit.casefold()]
    return None


def _check_compatibility(active, candidate):
    if active.provider != candidate.provider:
        raise BillError("Historical bills must be from the selected provider.")
    if not active.period or not candidate.period:
        raise BillError("Both bills need an unambiguous billing period.")
    if not active.identity or not candidate.identity:
        raise BillError("A clearly labelled account or service identifier is needed on both bills to match them privately.")
    if active.identity != candidate.identity:
        raise BillError("The account or service identifiers do not match across the bills.")
    if active.period == candidate.period:
        raise BillError("A bill for this period is already present.")
    if active.period.overlaps(candidate.period):
        raise BillError("This bill overlaps the active billing period.")
    if candidate.period.end >= active.period.start:
        raise BillError("Upload the most recent bill as the active bill. Historical periods must end before it begins.")
    if not active.currency or not candidate.currency or active.currency != candidate.currency:
        raise BillError("Both bills need the same single confirmed currency.")
    for key in USAGE_FIELDS:
        first, second = measured_value(active, key), measured_value(candidate, key)
        if first and second and first[1] != second[1]:
            raise BillError("Consumption units differ between the bills.")


def add_history(records, active, candidate, *, replace_period=None):
    """Return a validated replacement history, leaving the previous collection intact on error."""
    _check_compatibility(active, candidate)
    retained = [record for record in records if record.period != replace_period]
    if len(retained) >= MAX_HISTORICAL_BILLS:
        raise BillError(f"The session can hold up to {MAX_HISTORICAL_BILLS} historical bills.")
    for record in retained:
        if record.period == candidate.period:
            raise BillError("A bill for this period is already present.")
        if record.period.overlaps(candidate.period):
            raise BillError("This bill overlaps another historical billing period.")
        for key in USAGE_FIELDS:
            first, second = measured_value(record, key), measured_value(candidate, key)
            if first and second and first[1] != second[1] and record.identity == candidate.identity:
                raise BillError("Consumption units differ across historical bills.")
    return sorted([*retained, candidate], key=lambda record: record.period)


def comparable_history(active, records):
    """Filter on every use because the user can replace the active bill."""
    compatible = []
    for record in records:
        try:
            _check_compatibility(active, record)
        except BillError:
            continue
        compatible.append(record)
    return tuple(sorted(compatible, key=lambda record: record.period))
