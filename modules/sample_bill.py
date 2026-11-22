
# ==========================================================
# EIDO AI CUSTOMER ASSISTANT
# Enrique Ennis - Data & Sample Bill Developer
# Sample Bill Data Module
# ==========================================================

import json
from pathlib import Path


# Locate the sample bill JSON file
PROJECT_FOLDER = Path(__file__).resolve().parent.parent

SAMPLE_BILL_FILE = (
    PROJECT_FOLDER / "data" / "demo" / "sample_jps_bill.json"
)


def load_sample_bill():
    """Load the sample electricity bill from the JSON file."""

    try:
        with open(SAMPLE_BILL_FILE, "r", encoding="utf-8") as file:
            bill_data = json.load(file)

        return bill_data

    except FileNotFoundError:
        print("Sample bill file could not be found.")
        return None

    except json.JSONDecodeError:
        print("There is an error in the sample bill JSON file.")
        return None


def get_bill_information():
    """Return the main information from the sample bill."""

    bill = load_sample_bill()

    if bill is None:
        return None

    return {
        "customer_name": bill["customer_name"],
        "account_number": bill["account_number"],
        "provider": bill["utility_provider"],
        "billing_period": bill["billing_period"],
        "due_date": bill["due_date"],
        "units_used": bill["electricity_consumption_kwh"],
        "total_amount_due": bill["total_amount_due"],
        "currency": bill["currency"]
    }
