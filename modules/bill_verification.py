
# ==========================================================
# EIDO AI CUSTOMER ASSISTANT
# Electricity Bill Charge Verification
# ==========================================================

from decimal import Decimal, InvalidOperation


CHARGE_FIELDS = {
    "energy_charge": "Energy Charge",
    "fuel_charge": "Fuel Charge",
    "ipp_variable_charge": "IPP Variable Charge",
    "customer_charge": "Customer Charge",
    "fx_adjustment": "FX Adjustment",
    "gct": "GCT"
}


def verify_bill_charges(details):
    """
    Compare extracted bill charges with the extracted total.

    Missing charges are not treated as zero.
    """

    missing_charges = []
    charge_total = Decimal("0.00")

    for field, label in CHARGE_FIELDS.items():

        value = details.get(field, "Not found")

        if not value or value == "Not found":

            missing_charges.append(label)

        else:

            try:

                amount = Decimal(
                    str(value).replace(",", "").replace("$", "").strip()
                )

                if amount < 0:
                    raise InvalidOperation

                charge_total += amount

            except InvalidOperation:

                missing_charges.append(label)

    total_text = details.get("total_amount_due", "Not found")

    if not total_text or total_text == "Not found":

        return {
            "status": "Incomplete",
            "charge_total": None,
            "bill_total": None,
            "difference": None,
            "missing_charges": missing_charges,
            "message": "The total amount due could not be identified."
        }

    try:

        bill_total = Decimal(
            str(total_text).replace(",", "")
            .replace("$", "")
            .replace("JMD", "")
            .strip()
        )

        if bill_total < 0:
            raise InvalidOperation

    except InvalidOperation:

        return {
            "status": "Invalid",
            "charge_total": None,
            "bill_total": None,
            "difference": None,
            "missing_charges": missing_charges,
            "message": "The extracted total amount is invalid."
        }

    if missing_charges:

        return {
            "status": "Incomplete",
            "charge_total": charge_total,
            "bill_total": bill_total,
            "difference": None,
            "missing_charges": missing_charges,
            "message": (
                "Some charges are missing. "
                "A complete comparison cannot be performed."
            )
        }

    difference = bill_total - charge_total

    if abs(difference) <= Decimal("0.01"):

        status = "Match"
        message = "The extracted charges add up to the bill total."

    else:

        status = "Mismatch"
        message = (
            "The extracted charges do not add up to the bill total. "
            "Check for additional charges, credits or extraction errors."
        )

    return {
        "status": status,
        "charge_total": charge_total,
        "bill_total": bill_total,
        "difference": difference,
        "missing_charges": [],
        "message": message
    }
