"""Identify bill issuers, parse documented fields and answer from bill evidence."""

import re
from hmac import digest
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from config import DEFAULT_RELEVANCE_THRESHOLD
from modules.backend import MAX_QUESTION_LENGTH, answer_question
from modules.bill_document import BillError, extract_bill_lines
from modules.response_handler import SENSITIVE_PROMPT, supporting_excerpt
from modules.support_routing import Referral, triage
from modules.vector_retrieval import ProviderIndex


ISSUERS = {
    "JPS": r"jps|jamaica public service(?: company)?(?: limited| ltd\.?)?",
    "NWC": r"nwc|national water commission(?: of jamaica)?",
    "FLOW": r"flow(?: jamaica)?|cable (?:&|and) wireless jamaica(?: limited| ltd\.?)?",
    "DIGICEL": r"digicel(?: jamaica| \(jamaica\))?(?: limited| ltd\.?)?",
}
ISSUER_HEADERS = {
    provider: re.compile(
        rf"(?:(?:issuer|provider|billed by)\s*:\s*)?(?:{name})"
        r"(?:\s*[-|:]\s*|\s+)?(?:(?:utility |electricity |water |service |tax )?"
        r"(?:bill|invoice|statement))?",
        re.IGNORECASE,
    )
    for provider, name in ISSUERS.items()
}


@dataclass(frozen=True)
class FieldSpec:
    label: str
    kind: str
    aliases: tuple[str, ...] = ()

    @property
    def labels(self):
        return (self.label, *self.aliases)


COMMON_FIELDS = {
    "billing_period": FieldSpec("Billing period", "period", ("service period", "billing cycle")),
    "bill_date": FieldSpec("Bill date", "date", ("invoice date", "statement date", "date issued")),
    "current_charges": FieldSpec("Current charges", "money", ("total current charges", "new charges")),
    "previous_balance": FieldSpec("Previous balance", "money", ("prior balance", "balance brought forward")),
    "payments": FieldSpec("Payments", "money", ("payments received", "payment received", "total payments")),
    "credits": FieldSpec("Credits", "money", ("credit applied", "credits applied", "total credits")),
    "outstanding_balance": FieldSpec("Outstanding balance", "money", ("past due balance",)),
    "amount_due": FieldSpec("Total amount due", "money", ("amount due", "total due", "balance due", "amount payable")),
    "due_date": FieldSpec("Payment due date", "date", ("due date", "pay by", "payment deadline")),
    "tax": FieldSpec("Taxes", "money", ("tax", "total tax", "gct", "general consumption tax")),
    "service_fees": FieldSpec("Service fees", "money", ("service fee", "service charges", "service charge")),
}
EXTRA_LINE_ITEMS = {
    "late_fee": FieldSpec("Late fee", "money", ("late payment fee",)),
    "installation": FieldSpec("Installation charge", "money", ("installation fee",)),
    "equipment": FieldSpec("Equipment rental", "money", ("modem rental", "router rental")),
    "discount": FieldSpec("Discount", "money", ("promotional discount",)),
}
PACKAGE = FieldSpec("Package", "package", ("plan", "service plan", "subscription package", "internet package", "mobile package"))
SUBSCRIPTION = FieldSpec("Subscription charges", "money", ("subscription fee", "monthly package charge"))
PACKAGE_CHARGE = FieldSpec("Package charge", "money", ("package charges", "plan charge", "plan charges"))
PROVIDER_FIELDS = {
    "JPS": {
        "electricity_usage": FieldSpec(
            "Electricity consumption", "kwh", ("electricity usage", "energy usage", "kwh used", "consumption (kwh)", "usage (kwh)")
        ),
        "electricity_charges": FieldSpec("Electricity charges", "money", ("energy charge", "energy charges")),
        "fuel_charge": FieldSpec("Fuel charge", "money", ("fuel charges", "fuel adjustment", "fuel surcharge")),
        "fixed_charge": FieldSpec("Fixed charge", "money", ("customer charge", "basic charge")),
    },
    "NWC": {
        "water_usage": FieldSpec("Water consumption", "water", ("water usage", "consumption (m³)", "usage (m3)")),
        "water_charges": FieldSpec("Water charges", "money", ("water charge",)),
        "sewerage": FieldSpec("Sewerage charges", "money", ("sewerage charge", "sewerage fee", "sewer charge")),
    },
    "FLOW": {"package": PACKAGE, "subscription": SUBSCRIPTION, "package_charge": PACKAGE_CHARGE},
    "DIGICEL": {
        "package": PACKAGE,
        "subscription": SUBSCRIPTION,
        "package_charge": PACKAGE_CHARGE,
        "data_usage": FieldSpec("Data usage", "data", ("data used", "mobile data usage")),
        "data_charge": FieldSpec("Data charge", "money", ("data charges", "data add-on charge", "out-of-bundle data charge")),
        "roaming": FieldSpec("Roaming charge", "money", ("roaming charges",)),
    },
}

NUMBER = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,12})(?:\.[0-9]{1,3})?"
MONEY = re.compile(
    rf"(?P<sign>-)?\s*(?P<currency>JMD|JA\$|J\$|USD|US\$|\$)?\s*(?P<after>-)?\s*"
    rf"(?P<amount>{NUMBER})\s*(?P<direction>CR|DR)?", re.IGNORECASE,
)
MONEY_CURRENCIES = {"JA$": "JMD", "J$": "JMD", "US$": "USD"}
USAGE_UNITS = {
    "kwh": ("kWh",),
    "water": ("m³", "m3", "L", "litre", "litres", "liter", "liters", "gal", "gallons"),
    "data": ("MB", "GB", "TB"),
}
DATE_TEXT = (
    r"(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{4}|"
    r"\d{1,2}[ -][A-Za-z]{3,9}[ ,\-]+\d{4}|[A-Za-z]{3,9} \d{1,2},? \d{4})"
)
PERIOD = re.compile(rf"({DATE_TEXT})\s*(?:to|through|[-–—/])\s*({DATE_TEXT})", re.IGNORECASE)
PACKAGE_TERMS = frozenset(
    "basic broadband business combo data family fiber fibre fix fixed flex flow home internet "
    "lite lte mobile plus postpaid prepaid premium prime pro smart speed standard starter super "
    "talk tv ultimate unlimited voice gb mb tb kbps mbps gbps g".split()
)
PACKAGE_TEXT = re.compile(r"[A-Za-z0-9 +./-]+")
IDENTIFIER_LABELS = {
    "account": ("account number", "account no", "account id", "billing account number"),
    "service": ("service number", "service id", "service account number", "subscription id"),
    "meter": ("meter number", "meter no", "meter id"),
    "phone": ("mobile number", "phone number", "telephone number"),
}


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str | None

    def display(self):
        return f"{self.currency or ''} {self.amount:,.2f}".strip()


@dataclass(frozen=True)
class BillEvidence:
    location: str
    excerpt: str = field(repr=False)


@dataclass(frozen=True)
class BillField:
    label: str
    status: str
    value: str | Money | None = field(default=None, repr=False)
    evidence: tuple[BillEvidence, ...] = field(default=(), repr=False)

    @property
    def display(self):
        if self.status == "ambiguous":
            return "Conflicting or unreadable values"
        if self.status == "missing":
            return "Not found"
        return self.value.display() if isinstance(self.value, Money) else self.value


@dataclass(frozen=True)
class Bill:
    provider: str
    fields: dict[str, BillField] = field(repr=False)
    index: ProviderIndex = field(repr=False)
    identity: tuple[tuple[str, bytes], ...] = field(default=(), repr=False)


@dataclass(frozen=True)
class BillAnswer:
    text: str
    kind: str
    evidence: tuple[BillEvidence, ...] = ()
    referrals: tuple[Referral, ...] = ()


def identify_issuer(lines):
    # Scan headers, never the filename or incidental mentions in body text.
    header_lines = lines[:12] if lines[0].page is None else [line for line in lines if line.number <= 10]
    identified = {
        provider for provider, pattern in ISSUER_HEADERS.items()
        if any(pattern.fullmatch(line.text) for line in header_lines)
    }
    if len(identified) != 1:
        raise BillError("The issuer could not be identified confidently. Upload a bill with a clear provider header.")
    return identified.pop()


def _date_value(text):
    text = re.sub(r"[ ,]+", " ", text.strip())
    formats = ("%Y-%m-%d", "%Y/%m/%d", "%d %B %Y", "%d %b %Y", "%d-%B-%Y", "%d-%b-%Y", "%B %d %Y", "%b %d %Y")
    day_first = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", text)
    if day_first:
        day, month, year = map(int, day_first.groups())
        if day <= 12:
            return None
        try:
            return date(year, month, day)
        except ValueError:
            return None
    for date_format in formats:
        try:
            return datetime.strptime(text, date_format).date()
        except ValueError:
            continue
    return None


def _parse_value(kind, text, label):
    if len(text) > 90:
        return None
    if kind == "money":
        match = MONEY.fullmatch(text)
        if not match or (match["sign"] and match["after"]):
            return None
        amount = Decimal(match["amount"].replace(",", ""))
        if amount.as_tuple().exponent < -2 or abs(amount) >= Decimal("1000000000000"):
            return None
        currency = match["currency"].upper() if match["currency"] else None
        if currency is None and re.fullmatch(r"[0-9]{8,}", match["amount"]):
            return None
        if match["sign"] or match["after"] or (match["direction"] or "").upper() == "CR":
            amount = -abs(amount)
        return Money(amount, MONEY_CURRENCIES.get(currency, currency))
    if kind == "date":
        parsed = _date_value(text)
        return parsed.isoformat() if parsed else None
    if kind == "period":
        match = PERIOD.fullmatch(text)
        if match:
            start, end = map(_date_value, match.groups())
            if start and end and start <= end:
                return f"{start.isoformat()} to {end.isoformat()}"
        return None
    if kind == "package":
        tokens = re.findall(r"[A-Za-z]+|[0-9]+|[^\w\s]", text)
        if tokens and PACKAGE_TEXT.fullmatch(text) and any(token.lower() in PACKAGE_TERMS for token in tokens) and all(
            token.lower() in PACKAGE_TERMS or token in "+./-" or (token.isascii() and token.isdecimal() and len(token) <= 4)
            for token in tokens
        ):
            return text
        return None
    units = "|".join(map(re.escape, USAGE_UNITS[kind]))
    match = re.fullmatch(rf"({NUMBER})\s*({units})", text, re.IGNORECASE)
    if match:
        return f"{match[1]} {match[2]}"
    implied_unit = re.search(r"\((kwh|m³|m3)\)$", label, re.IGNORECASE)
    if implied_unit and re.fullmatch(NUMBER, text):
        return f"{text} {implied_unit[1]}"
    return None


def _field_labels(specs):
    return {label.casefold(): key for key, spec in specs.items() for label in spec.labels}


def _label_pattern(labels):
    return "|".join(map(re.escape, sorted(labels, key=len, reverse=True)))


def _collect_fields(lines, specs):
    labels = _field_labels(specs)
    pattern = re.compile(rf"^({_label_pattern(labels)})(?:(?:\s*[:=]\s*|\s+)(.*))?$", re.IGNORECASE)
    candidates = {key: {} for key in specs}
    uncertain = set()
    for index, line in enumerate(lines):
        match = pattern.fullmatch(line.text)
        if not match:
            continue
        label = match[1].casefold()
        key = labels[label]
        text = match[2]
        location = line.location
        if not text and index + 1 < len(lines):
            following = lines[index + 1]
            if following.page == line.page and following.number == line.number + 1 and not pattern.fullmatch(following.text):
                text = following.text
                location = f"{location} and line {following.number}"
        if not text:
            continue
        value = _parse_value(specs[key].kind, text, label)
        if value is None:
            uncertain.add(key)
        else:
            # Only export allowlisted labels and validated values, never arbitrary surrounding text.
            candidates[key].setdefault(value, []).append(BillEvidence(location, f"{match[1]}: {text}"))

    fields = {}
    for key, spec in specs.items():
        values = candidates[key]
        if key in uncertain or len(values) > 1:
            fields[key] = BillField(spec.label, "ambiguous")
        elif values:
            value, evidence = next(iter(values.items()))
            fields[key] = BillField(spec.label, "extracted", value, tuple(evidence))
        else:
            fields[key] = BillField(spec.label, "missing")
    return fields


def _matching_identity(lines, provider, comparison_key):
    labels = {label: kind for kind, names in IDENTIFIER_LABELS.items() for label in names}
    pattern = re.compile(
        rf"^({_label_pattern(labels)})\.?(?:\s*[:=#]\s*|\s+)(.+)$", re.IGNORECASE,
    )
    identifiers = {}
    for line in lines:
        match = pattern.fullmatch(line.text)
        if not match:
            continue
        kind = labels[match[1].casefold()]
        raw = match[2]
        normalized = re.sub(r"[ +()-]", "", raw).upper()
        if not re.fullmatch(r"[A-Z0-9]{4,32}", normalized) or not any(char.isdigit() for char in normalized):
            return ()
        token = digest(comparison_key, f"{provider}\0{kind}\0{normalized}".encode("ascii"), "sha256")
        if kind in identifiers and identifiers[kind] != token:
            return ()
        identifiers[kind] = token
    return tuple(sorted(identifiers.items()))


def analyze_bill(filename, data, provider, *, comparison_key=None, build_index=True):
    """Validate the selected issuer and keep only explicit billing fields and evidence."""
    provider = provider.strip().upper()
    if provider not in PROVIDER_FIELDS:
        raise BillError("Choose a supported utility provider.")
    lines = extract_bill_lines(filename, data)
    issuer = identify_issuer(lines)
    if issuer != provider:
        raise BillError(f"This bill appears to be from {issuer}. Open that provider before uploading it.")
    specs = {**COMMON_FIELDS, **PROVIDER_FIELDS[provider], **EXTRA_LINE_ITEMS}
    fields = _collect_fields(lines, specs)
    identity = _matching_identity(lines, provider, comparison_key) if comparison_key else ()
    excerpts = {
        evidence: None for item in fields.values() for evidence in item.evidence
    } if build_index else {}
    passages = [
        {"provider": provider, "passage_id": f"bill-{number}", "text": evidence.excerpt, "evidence": evidence}
        for number, evidence in enumerate(excerpts, start=1)
    ]
    return Bill(provider, fields, ProviderIndex(passages), identity)


POLICY_QUESTION = re.compile(
    r"\b(?:polic(?:ies|y)|tariffs?|rates?|rules?|what does .{2,100} mean|"
    r"how (?:(?:do|can|should) (?:i|we)|to) (?:pay|contact|report|subscribe|cancel|upgrade|reset)|"
    r"(?:service|outage) (?:information|support)|who (?:do i|can i|should i) contact)\b",
    re.IGNORECASE,
)
EXPLICIT_POLICY = re.compile(
    r"\b(?:polic(?:ies|y)|rules?|what does .{2,100} mean)\b|^(?:please\s+)?what is (?:a|an)\s+",
    re.IGNORECASE,
)
ACTIVE_BILL_MENTION = re.compile(r"\b(?:this|my|the uploaded)\s+bill\b", re.IGNORECASE)
EXACT_QUESTION = re.compile(
    r"^(?:please\s+)?(?P<intent>how much|how many|when|which|what (?:is|are|was|were|do i|did i|does))\b",
    re.IGNORECASE,
)
UNSUPPORTED_QUALIFIER = re.compile(
    r"\b(?:would|could|will|estimate|forecast|next (?:month|bill|period|year)|"
    r"last (?:month|bill|period|year)|before this|after this|higher|lower|changed|increased)\b",
    re.IGNORECASE,
)
CALCULATION_QUESTION = re.compile(r"\b(?:add|sum|combined|plus|together)\b", re.IGNORECASE)
PRIVATE_LOOKUP = re.compile(
    r"\b(?:account|customer|meter|phone|mobile|service|subscription|reference)\s*(?:number|id|no\.?|#)|"
    r"\b(?:name|address|email|pin|password)\b",
    re.IGNORECASE,
)
EXCERPT_CONTEXT = re.compile(
    r"^(?:please\s+)?(?:show(?: me)?(?: the)?|find(?: the)?|tell me about|look up)\s+|"
    r"\s+(?:on|in|from) (?:this|the|my) bill[?.!]*$", re.IGNORECASE,
)


def _is_policy_question(question):
    return bool(EXPLICIT_POLICY.search(question)) or (
        not ACTIVE_BILL_MENTION.search(question) and POLICY_QUESTION.search(question) is not None
    )


def _requested_fields(question, bill):
    specs = {**COMMON_FIELDS, **PROVIDER_FIELDS[bill.provider], **EXTRA_LINE_ITEMS}
    labels = _field_labels(specs)
    labels.update({"owe": "amount_due", "bill due": "due_date", "due on": "due_date"})
    if re.match(r"^(?:please\s+)?when\b", question, re.IGNORECASE):
        labels.update({"payment due": "due_date", "need to pay": "due_date"})
    if bill.provider == "JPS":
        labels.update({"kwh": "electricity_usage", "electricity did i use": "electricity_usage"})
    elif bill.provider == "NWC":
        labels["water did i use"] = "water_usage"
    elif bill.provider == "DIGICEL":
        labels["data did i use"] = "data_usage"
    pattern = re.compile(rf"(?<!\w)({_label_pattern(labels)})(?!\w)", re.IGNORECASE)
    return tuple(dict.fromkeys(labels[match[1].casefold()] for match in pattern.finditer(question)))


def _calculate(keys, bill):
    if set(keys) != {"tax", "service_fees"}:
        return BillAnswer("I can add separately listed taxes and service fees when both are clear.", "Unavailable")
    tax, fee = (bill.fields[key] for key in ("tax", "service_fees"))
    if (
        not isinstance(tax.value, Money) or not isinstance(fee.value, Money)
        or tax.value.currency not in {"JMD", "USD"} or tax.value.currency != fee.value.currency
    ):
        return BillAnswer("A calculation requires clear taxes and service fees in the same identified currency.", "Unavailable")
    total = Money(tax.value.amount + fee.value.amount, tax.value.currency)
    return BillAnswer(f"Taxes plus service fees: {total.display()}.", "Calculated", tax.evidence + fee.evidence)


def _answer_from_bill(question, bill):
    unavailable = BillAnswer("That information could not be established from the uploaded bill.", "Unavailable")
    if UNSUPPORTED_QUALIFIER.search(question):
        return unavailable

    keys = _requested_fields(question, bill)
    if CALCULATION_QUESTION.search(question):
        return _calculate(keys, bill)
    exact = EXACT_QUESTION.match(question)
    if exact:
        intent = exact["intent"].casefold()
        if intent == "when" and not set(keys) <= {"due_date", "billing_period"}:
            return unavailable
        if intent == "how many" and not set(keys) <= {"electricity_usage", "water_usage", "data_usage"}:
            return unavailable
        if not keys or re.search(r"\b(?:rate|tariff|means?|based on|determined|calculated)\b", question, re.IGNORECASE):
            return unavailable
        fields = [bill.fields[key] for key in keys]
        evidence = tuple(dict.fromkeys(source for item in fields for source in item.evidence))
        return BillAnswer(
            "\n".join(f"{item.label}: {item.display}" for item in fields),
            "Extracted from uploaded bill" if evidence else "Unavailable", evidence,
        )
    query = EXCERPT_CONTEXT.sub("", question).strip(" ?.!")
    matches = bill.index.retrieve(query, bill.provider, top_k=3)
    evidence = tuple(
        match["evidence"] for match in matches
        if match["score"] >= DEFAULT_RELEVANCE_THRESHOLD and supporting_excerpt(query, match["text"], "production")
    )
    if evidence:
        return BillAnswer("\n".join(source.excerpt for source in evidence), "From uploaded bill", evidence)
    return BillAnswer("I couldn't find enough supporting evidence in this bill.", "Unavailable")


def answer_bill_question(question, bill):
    """Answer from the active bill or the approved public corpus, with distinct evidence."""
    if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_LENGTH:
        return BillAnswer("Enter a question of up to 1,200 characters.", "Unavailable")
    question = " ".join(question.split())
    if escalation := triage(question, bill.provider):
        reason, answer, referrals = escalation
        kind = "Urgent safety guidance" if reason == "urgent_safety" else "Provider assistance"
        return BillAnswer(answer, kind, referrals=tuple(referrals))
    if SENSITIVE_PROMPT.search(question) or PRIVATE_LOOKUP.search(question):
        return BillAnswer("Personal identifiers are excluded from bill answers.", "Unavailable")
    if not _is_policy_question(question):
        return _answer_from_bill(question, bill)

    response = answer_question(question, bill.provider, mode="production")
    evidence = tuple(
        BillEvidence(
            f"{source['title'] or source['filename']} | page {source['page']} | {source['passage_id']}"
            + (f"\n{source['source_url']}" if source["source_url"] else ""),
            source["evidence"],
        )
        for source in response["sources"]
    )
    kind = "Approved public provider documents" if evidence else "Public evidence unavailable"
    return BillAnswer(response["answer"], kind, evidence, tuple(response.get("referrals", ())))
