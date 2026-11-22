
# ==========================================================
# EIDO AI CUSTOMER ASSISTANT
# Customer Bill Information Extractor
# ==========================================================

import re


def find_value(patterns, text):
    """Find information using a list of text patterns."""

    for pattern in patterns:

        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip()

    return "Not found"


def find_charge(labels, text):
    """Extract a monetary charge from a bill."""

    for label in labels:

        pattern = (
            rf"{label}"
            rf"[ \t]*(?:\([^)]+\))?"
            rf"[ \t:=-]*"
            rf"(?:JMD[ \t]*)?"
            rf"(?:\$[ \t]*)?"
            rf"([\d,]+(?:\.\d{{1,2}})?)"
        )

        match = re.search(
            pattern,
            text,
            re.IGNORECASE | re.MULTILINE
        )

        if match:
            return match.group(1).strip()

    return "Not found"


def extract_bill_details(text):
    """Extract customer information and charges from a utility bill."""

    details = {}

    # ------------------------------------------------------
    # CUSTOMER NAME
    # ------------------------------------------------------

    details["customer_name"] = find_value(
        [
            r"Customer\s+Name\s*[:\-]?\s*([^\n]+)",
            r"Name\s*[:\-]\s*([^\n]+)"
        ],
        text
    )

    # ------------------------------------------------------
    # ACCOUNT NUMBER
    # ------------------------------------------------------

    details["account_number"] = find_value(
        [
            r"Account\s*(?:Number|No\.?|#)\s*[:\-]?\s*([A-Z0-9\-]+)",
            r"Customer\s+Account\s*[:\-]?\s*([A-Z0-9\-]+)"
        ],
        text
    )

    # ------------------------------------------------------
    # UTILITY PROVIDER
    # ------------------------------------------------------

    provider_names = [
        "Jamaica Public Service",
        "JPS",
        "NWC",
        "Digicel",
        "Flow"
    ]

    details["utility_provider"] = "Not found"

    for provider in provider_names:

        if re.search(
            rf"\b{re.escape(provider)}\b",
            text,
            re.IGNORECASE
        ):

            details["utility_provider"] = provider
            break

    # ------------------------------------------------------
    # BILLING PERIOD
    # ------------------------------------------------------

    details["billing_period"] = find_value(
        [
            r"Billing\s+Period\s*[:\-]?\s*([^\n]+)",
            r"Period\s*[:\-]\s*([^\n]+)"
        ],
        text
    )

    # ------------------------------------------------------
    # DUE DATE
    # ------------------------------------------------------

    details["due_date"] = find_value(
        [
            r"Due\s+Date\s*[:\-]?\s*([^\n]+)",
            r"Payment\s+Due\s*[:\-]?\s*([^\n]+)"
        ],
        text
    )

    # ------------------------------------------------------
    # ELECTRICITY CONSUMPTION
    # ------------------------------------------------------

    details["units_used"] = find_value(
        [
            r"(?:Electricity\s+)?"
            r"(?:Consumption|Usage|Units)\s*(?:Used)?"
            r"\s*[:\-]?\s*([\d,]+(?:\.\d+)?)\s*(?:kWh|units)?",

            r"([\d,]+(?:\.\d+)?)\s*kWh"
        ],
        text
    )

    # ------------------------------------------------------
    # INDIVIDUAL JPS BILL CHARGES
    # ------------------------------------------------------

    details["energy_charge"] = find_charge(
        [
            r"Energy\s+Charge"
        ],
        text
    )

    details["fuel_charge"] = find_charge(
        [
            r"Fuel\s+Charge"
        ],
        text
    )

    details["ipp_variable_charge"] = find_charge(
        [
            r"IPP\s+Variable\s+Charge",
            r"IPP\s+Charge"
        ],
        text
    )

    details["customer_charge"] = find_charge(
        [
            r"Customer\s+Charge"
        ],
        text
    )

    details["fx_adjustment"] = find_charge(
        [
            r"FX\s+Adjustment",
            r"Foreign\s+Exchange\s+Adjustment"
        ],
        text
    )

    details["gct"] = find_charge(
        [
            r"General\s+Consumption\s+Tax",
            r"GCT"
        ],
        text
    )

    # ------------------------------------------------------
    # TOTAL AMOUNT DUE
    # ------------------------------------------------------

    details["total_amount_due"] = find_value(
        [
            r"Total\s+Amount\s+Due\s*[:\-]?\s*"
            r"(?:JMD\s*)?(?:\$)?\s*([\d,]+(?:\.\d{1,2})?)",

            r"Amount\s+Due\s*[:\-]?\s*"
            r"(?:JMD\s*)?(?:\$)?\s*([\d,]+(?:\.\d{1,2})?)",

            r"Total\s+Due\s*[:\-]?\s*"
            r"(?:JMD\s*)?(?:\$)?\s*([\d,]+(?:\.\d{1,2})?)"
        ],
        text
    )

    return details


def get_missing_fields(details):
    """Identify important bill information that was not found."""

    required_fields = {
        "customer_name": "Customer Name",
        "account_number": "Account Number",
        "utility_provider": "Utility Provider",
        "due_date": "Due Date",
        "units_used": "Electricity Consumption",
        "total_amount_due": "Total Amount Due"
    }

    missing_fields = []

    for field, label in required_fields.items():

        value = details.get(field, "Not found")

        if not value or value == "Not found":
            missing_fields.append(label)

    return missing_fields
