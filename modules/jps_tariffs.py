
# ==========================================================
# EIDO - JPS TARIFF CONFIGURATION
# Residential and Commercial Customer Categories
# ==========================================================

JPS_TARIFF_CLASSES = {
    "Residential": {
        "rate_class": "Rate 10",
        "gct_rate": 0.07,
        "description": "Residential household customers"
    },

    "Small Commercial": {
        "rate_class": "Rate 20",
        "gct_rate": 0.15,
        "description": "Commercial customers with demand below 25 kVA"
    },

    "Large Commercial": {
        "rate_class": "Rate 40",
        "gct_rate": 0.15,
        "description": "Commercial customers with demand of 25 kVA or more"
    },

    "Medium Voltage Commercial": {
        "rate_class": "Rate 50",
        "gct_rate": 0.15,
        "description": "Eligible commercial customers using medium voltage"
    },

    "Large Industrial": {
        "rate_class": "Rate 70",
        "gct_rate": 0.15,
        "description": "Large industrial customers meeting JPS demand requirements"
    }
}


def get_jps_tariff_profile(customer_type):
    """Return the tariff profile for a JPS customer category."""

    return JPS_TARIFF_CLASSES.get(customer_type)


def get_jps_customer_types():
    """Return the available JPS customer categories."""

    return list(JPS_TARIFF_CLASSES.keys())
