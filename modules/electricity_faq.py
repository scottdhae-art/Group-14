
import re

ELECTRICITY_FAQS = {
    "Why is my electricity bill so high?": {
        "keywords": [
            "high bill", "expensive bill", "bill expensive",
            "light bill expensive", "bill too high",
            "why is my bill high", "costly electricity"
        ],
        "answer": (
            "Your electricity bill may be high because of increased "
            "appliance usage, air conditioning, water heaters, faulty "
            "equipment or changes in electricity rates. Check your "
            "electricity consumption to identify possible increases."
        )
    },

    "How can I reduce my electricity bill?": {
        "keywords": [
            "reduce bill", "lower bill", "save electricity",
            "save energy", "lower electricity costs",
            "lower my electricity costs", "how can i lower",
            "how to reduce electricity", "spend less on electricity",
            "use less electricity", "cut electricity costs",
            "save on light bill"
        ],
        "answer": (
            "You can reduce your electricity bill by switching off "
            "unused appliances, using energy-efficient bulbs, limiting "
            "air conditioning, unplugging devices when not in use and "
            "monitoring your electricity consumption."
        )
    },

    "What happens if I pay my bill late?": {
        "keywords": [
            "late payment", "pay late", "miss payment",
            "overdue bill", "late bill"
        ],
        "answer": (
            "Late electricity payments may result in additional charges "
            "or disconnection, depending on your provider's policies. "
            "Contact your electricity provider to discuss your account."
        )
    },

    "How can I check my electricity balance?": {
        "keywords": [
            "check balance", "bill balance", "amount owed",
            "how much do i owe", "check my bill"
        ],
        "answer": (
            "You can check your electricity balance through your "
            "provider's online account, mobile app, customer service "
            "or by reviewing your latest electricity bill."
        )
    },

    "Why is my electricity meter running fast?": {
        "keywords": [
            "meter running fast", "fast meter", "meter moving fast",
            "meter spinning", "meter reading quickly"
        ],
        "answer": (
            "A meter may appear to run quickly because of high "
            "electricity consumption or an equipment problem. Compare "
            "your readings and contact your provider if you suspect "
            "a faulty meter."
        )
    },

    "What should I do during a power outage?": {
        "keywords": [
            "power outage", "no electricity", "no power",
            "lights went out", "electricity gone"
        ],
        "answer": (
            "During a power outage, switch off sensitive appliances, "
            "keep refrigerators closed and check whether nearby homes "
            "are also affected. Report the outage to your electricity "
            "provider."
        )
    },

    "Why do I experience frequent power outages?": {
        "keywords": [
            "frequent outages", "power keeps going",
            "electricity keeps going", "lights keep going off",
            "repeated outages"
        ],
        "answer": (
            "Frequent outages may be caused by bad weather, damaged "
            "power lines, equipment faults or maintenance work. Report "
            "repeated outages to your electricity provider."
        )
    },

    "How do I report a power outage?": {
        "keywords": [
            "report outage", "report power failure",
            "report no electricity", "tell provider about outage"
        ],
        "answer": (
            "Contact your electricity provider through its official "
            "customer service channels to report the outage. Provide "
            "your location and account details when requested."
        )
    },

    "Why is my meter reading different from my bill?": {
        "keywords": [
            "different meter reading", "wrong meter reading",
            "incorrect bill reading", "meter reading mismatch"
        ],
        "answer": (
            "Your meter reading may differ from your bill because of "
            "estimated readings, billing dates or recording errors. "
            "Compare the dates and readings, then contact your provider "
            "if the difference remains."
        )
    },

    "Which appliances use the most electricity?": {
        "keywords": [
            "high consumption appliances", "appliances use most",
            "most electricity", "power hungry appliances",
            "which appliances use more power"
        ],
        "answer": (
            "Air conditioners, water heaters, refrigerators, electric "
            "stoves and clothes dryers can use significant amounts of "
            "electricity. Actual usage depends on their efficiency "
            "and how often they operate."
        )
    },

    "How is my electricity bill calculated?": {
        "keywords": [
            "bill calculated", "calculate electricity bill",
            "how much electricity costs", "electricity charges"
        ],
        "answer": (
            "An electricity bill is generally calculated using the "
            "amount of electricity consumed, applicable rates, service "
            "charges, adjustments and taxes. Exact charges depend "
            "on your provider's billing rules."
        )
    },

    "How can I request a meter inspection?": {
        "keywords": [
            "meter inspection", "inspect my meter",
            "check faulty meter", "test my meter"
        ],
        "answer": (
            "Contact your electricity provider and request a meter "
            "inspection. Explain the problem and provide recent meter "
            "readings or bills if available."
        )
    }
}


def answer_electricity_question(question):
    """Find an FAQ answer using flexible keyword matching."""

    if not question or not question.strip():
        return "Please enter an electricity-related question."

    cleaned_question = re.sub(
        r"[^\w\s]", " ", question.lower()
    )
    cleaned_question = " ".join(cleaned_question.split())

    for faq_question, faq_data in ELECTRICITY_FAQS.items():

        cleaned_faq = re.sub(
            r"[^\w\s]", " ", faq_question.lower()
        )
        cleaned_faq = " ".join(cleaned_faq.split())

        if cleaned_question == cleaned_faq:
            return faq_data["answer"]

        for keyword in faq_data["keywords"]:
            cleaned_keyword = " ".join(keyword.lower().split())

            if cleaned_keyword in cleaned_question:
                return faq_data["answer"]

    # Additional flexible matching for electricity-saving questions
    saving_words = [
        "save", "reduce", "lower", "less", "cut"
    ]

    electricity_words = [
        "electricity", "energy", "power", "light bill",
        "electricity bill", "bill"
    ]

    if (
        any(word in cleaned_question for word in saving_words)
        and any(word in cleaned_question for word in electricity_words)
    ):
        return ELECTRICITY_FAQS[
            "How can I reduce my electricity bill?"
        ]["answer"]

    return (
        "Sorry, I could not find an answer to that question. "
        "Please try asking about electricity bills, payments, "
        "meters, power outages or electricity usage."
    )
