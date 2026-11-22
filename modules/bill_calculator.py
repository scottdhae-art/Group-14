
# ==========================================================
# EIDO AI CUSTOMER ASSISTANT
# Enrique Ennis - Data & Sample Bill Developer
# Bill Calculator Module
# ==========================================================

# Sample electricity tariff rates
ENERGY_RATE = 20.00
FUEL_RATE = 8.00
SERVICE_CHARGE = 600.00
FIXED_ADJUSTMENT = 250.00
TAX_RATE = 0.15


def calculate_bill(units_used):
    # Calculate energy charge
    energy_charge = units_used * ENERGY_RATE

    # Calculate fuel charge
    fuel_charge = units_used * FUEL_RATE

    # Calculate subtotal
    subtotal = energy_charge + fuel_charge + SERVICE_CHARGE + FIXED_ADJUSTMENT

    # Calculate tax
    tax = subtotal * TAX_RATE

    # Calculate final bill
    total_bill = subtotal + tax

    # Return the bill information
    return {
        "units_used": units_used,
        "energy_charge": energy_charge,
        "fuel_charge": fuel_charge,
        "service_charge": SERVICE_CHARGE,
        "fixed_adjustment": FIXED_ADJUSTMENT,
        "subtotal": subtotal,
        "tax": tax,
        "total_bill": total_bill
    }
