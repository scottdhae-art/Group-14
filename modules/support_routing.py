"""Deterministic triage and public navigation links, separate from the indexed corpus."""

import re
from typing import TypedDict


class Referral(TypedDict):
    label: str
    url: str


PROVIDER_SUPPORT = {
    "JPS": ("JPS customer care", "https://www.jpsco.com/jps-home/for-you-home-customer-centre/"),
    "NWC": ("NWC customer care", "https://w.nwcjamaica.com/customer_care.php"),
    "FLOW": ("Flow Jamaica support", "https://discoverflow.co/jamaica/support/overview"),
    "DIGICEL": ("Digicel Jamaica customer care", "https://www.digicelgroup.com/jm/en/contact"),
}
FIRE_BRIGADE = ("Jamaica Fire Brigade emergency medical services", "https://jfb.gov.jm/department/ems/")
ELECTRICAL_SAFETY = ("JPS electrical safety guidance", "https://www.jpsco.com/jps-hurricane-safety-tips/")
HURRICANE_SUPPORT = ("ODPEM disaster preparedness", "https://www.odpem.org.jm/general-safety-tips/")
APPEAL_SUPPORT = ("OUR utility appeals", "https://our.org.jm/consumer-information/appeals-process/")
PREPAREDNESS = re.compile(r"\b(?:hurricane (?:kit|prepar\w*)|(?:emergency|disaster) (?:kit|plan|supplies)|"
                          r"(?:prepare|ready)\b.{0,36}\b(?:hurricane|storm)|storm preparation)\b", re.I)
APPEALS = re.compile(r"\b(?:(?i:office of utilities regulation|utility (?:complaints?|appeals?|regulator)|"
                     r"(?:appeals?|complaints?)\b.{0,35}\bthe OUR)|OUR\s+(?i:appeals?|complaints?))\b")

PROVIDER_NAMES = re.compile(
    r"\b(jpsco|j\.?\s*p\.?\s*s|n\.?\s*w\.?\s*c|digicel|jamaica public service|national water commission|"
    r"(?<!water )(?<!air )(?<!power )flow(?!\s+(?:restrictors?|regulators?|meters?)\b))\b", re.I,
)
NAME_ALIASES = {"JAMAICAPUBLICSERVICE": "JPS", "NATIONALWATERCOMMISSION": "NWC", "JPSCO": "JPS"}
ELECTRICAL_EQUIPMENT = (
    r"(?:power\s+lines?|electrical\s+(?:wires?|lines?|equipment|panels?|cabinet)|"
    r"wires?|cables?|utility\s+poles?|poles?|transformers?|meters?|outlets?|sockets?|fuse box)"
)
HAZARD = r"(?:fall(?:s|en|ing)?|fell|knocked\s+down|downed|down|on\s+the\s+(?:ground|road)|exposed|dangling|hanging|sparks?|sparking|smoking|on\s+fire|burning|live)"
URGENT = re.compile(
    rf"\b(?:{ELECTRICAL_EQUIPMENT}\b.{{0,45}}\b{HAZARD}|{HAZARD}\b.{{0,45}}\b{ELECTRICAL_EQUIPMENT}"
    r"|electrocute[ds]?|electrocution|electric(?:al)? shock|electrical fire)\b",
    re.I,
)
RESTORATION = re.compile(
    r"\b(?:restoration (?:time|date|estimate)|(?:outage|restoration)\s+eta|"
    r"when\b.{0,45}\b(?:back|restored|return|resume)|how long\b.{0,45}\b(?:outage|without (?:power|water|service)))\b",
    re.I,
)
DISPUTE = re.compile(
    r"\b(?:billing dispute|disput(?:e|ing)\b.{0,30}\b(?:bill|charge|payment)|"
    r"(?:wrong|incorrect|unauthori[sz]ed|unrecognized|unrecognised)\s+(?:bill|charge|payment)|"
    r"charged (?:twice|incorrectly)|payment (?:is )?(?:missing|not showing))\b",
    re.I,
)

SUGGESTIONS = {
    "JPS": (
        ("Bills & payments", "How can I pay a JPS bill?"),
        ("Outage reporting", "How do I report a JPS power outage?"),
        ("Energy conservation", "How can I reduce electricity consumption?"),
        ("Hurricane preparation", "How should I prepare for a hurricane affecting my JPS service?"),
        ("Solar & net billing", "How do I apply for net billing with JPS?"),
    ),
    "NWC": (
        ("Bills & payments", "How can I pay an NWC bill?"),
        ("Outage reporting", "How do I report a water interruption to NWC?"),
        ("Water conservation", "How can I conserve water?"),
        ("Hurricane preparation", "How should I prepare for a hurricane affecting my NWC service?"),
    ),
    "FLOW": (
        ("Bills & payments", "How can I pay a Flow bill?"),
        ("Outage reporting", "How do I report a Flow internet interruption?"),
        ("Hurricane preparation", "How should I prepare for a hurricane affecting my Flow service?"),
    ),
    "DIGICEL": (
        ("Bills & payments", "How can I pay a Digicel bill?"),
        ("Outage reporting", "How do I report a Digicel service interruption?"),
        ("Hurricane preparation", "How should I prepare for a hurricane affecting my Digicel service?"),
    ),
}


def named_providers(question):
    names = (re.sub(r"[.\s]", "", match.group()).upper() for match in PROVIDER_NAMES.finditer(question))
    return tuple(dict.fromkeys(NAME_ALIASES.get(name, name) for name in names))


def strip_provider_names(question, *, preserve_products=False):
    def replacement(match):
        if preserve_products and match[0].casefold() == "digicel" and question[match.end():].startswith("+"):
            return match[0]
        return ""

    return " ".join(PROVIDER_NAMES.sub(replacement, question).split())


def infer_provider(question):
    electricity = re.search(r"\b(?:electricity|power (?:cuts?|outages?)|light bills?|solar|net[- ]billing|kwh)\b", question, re.I)
    water = re.search(r"\b(?:water|sewerage)\b", question, re.I)
    if electricity and not water:
        return ("JPS",)
    if water and not electricity:
        return ("NWC",)
    return ()


def general_topic(question):
    """Choose national public guidance only when a general topic is explicit."""
    return bool(PREPAREDNESS.search(question) or APPEALS.search(question))


def support_referrals(providers):
    return [Referral(label=label, url=url) for label, url in (
        PROVIDER_SUPPORT[provider] for provider in dict.fromkeys(providers) if provider in PROVIDER_SUPPORT
    )]


def evidence_referrals(question, providers):
    """Offer official reading links when the approved local index cannot answer."""
    referrals = support_referrals(providers)
    if "JPS" in providers and re.search(r"\b(?:solar|net[- ]billing)\b", question, re.I):
        referrals.append(Referral(label="Jamaica Ministry net-billing documents",
                                  url="https://www.mset.gov.jm/document-category/net-billing/"))
    if PREPAREDNESS.search(question) or re.search(r"\bhurricanes?\b", question, re.I):
        label, url = HURRICANE_SUPPORT
        referrals.append(Referral(label=label, url=url))
    if APPEALS.search(question):
        label, url = APPEAL_SUPPORT
        referrals.append(Referral(label=label, url=url))
    return referrals


def triage(question, provider=None):
    """Return a fixed safety or human-escalation response before searching any index."""
    if URGENT.search(question):
        label, url = FIRE_BRIGADE
        safety_label, safety_url = ELECTRICAL_SAFETY
        return (
            "urgent_safety",
            "Stay away from the wire or hazardous equipment. Keep others away and avoid touching it or anything in contact "
            "with it. If someone is injured or in immediate danger in Jamaica, call 110 for the Jamaica Fire Brigade. "
            "Report the electrical hazard to JPS from a safe location. EIDO cannot dispatch help.",
            [Referral(label=label, url=url), Referral(label=safety_label, url=safety_url), *support_referrals(("JPS",))],
        )
    providers = (provider.upper(),) if provider else named_providers(question) or infer_provider(question)
    referrals = support_referrals(providers)
    if RESTORATION.search(question):
        return (
            "live_status",
            "EIDO has no live restoration estimate. Check your provider's official support channel for current updates.",
            referrals,
        )
    if DISPUTE.search(question):
        return (
            "human_support",
            "A provider representative needs to review this billing or payment issue. Use your provider's official support "
            "channel and share account details only through that channel.",
            referrals,
        )
    return None
