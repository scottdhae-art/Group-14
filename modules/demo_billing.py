"""Validate and prepare the deliberately fictional JPS demonstration series."""

import json
from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from config import PROJECT_ROOT
from modules.bill_calculator import SampleBill, nonnegative_decimal
from modules.bill_history import BillingPeriod


@dataclass(frozen=True)
class DemoBill:
    period: BillingPeriod
    usage: Decimal
    amount: Decimal
    status: str


def load_demo_bills(path=PROJECT_ROOT / "data/demo/fictional_customer_bills.json"):
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if data["fictional"] is not True or data["provider"] != "JPS" or data["currency"] != "JMD":
        raise ValueError("Fictional JPS data is required.")
    customer = data["customer"]
    if not customer["Customer_ID"].strip().startswith("TRAINING-") or customer["Telephone"].strip() != "TRAINING ONLY - NO DIALABLE NUMBER":
        raise ValueError("The demonstration requires a fictional identifier and contact marker.")
    calculator = SampleBill.load()
    bills = []
    months = set()
    for row in data["bills"]:
        start = date.fromisoformat(row["Month"].strip() + "-01")
        if start in months:
            raise ValueError("Duplicate simulated billing month.")
        months.add(start)
        end = start.replace(day=monthrange(start.year, start.month)[1])
        usage = nonnegative_decimal(row["Usage_kWh"])
        amount = nonnegative_decimal(row["Bill_Amount"])
        if amount != calculator.calculate(usage).total:
            raise ValueError("The amount does not match the fictional calculator.")
        due = date.fromisoformat(row["Payment_Due_Date"].strip())
        paid = date.fromisoformat(row["Simulated_Payment_Date"].strip()) if row["Simulated_Payment_Date"] else None
        if due <= end or (paid and paid <= end):
            raise ValueError("Payment dates must follow the simulated billing period.")
        status = "Outstanding" if paid is None else "Early" if paid < due else "Late" if paid > due else "On time"
        if row["Payment_Status"].strip() != status:
            raise ValueError("The payment status does not match the simulated dates.")
        bills.append(DemoBill(BillingPeriod(start, end), usage, amount, status))
    return tuple(sorted(bills, key=lambda bill: bill.period))
