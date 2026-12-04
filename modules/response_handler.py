"""Build extractive answers and structured refusals from ranked evidence."""

import re
from typing import NotRequired, TypedDict

from modules.tfidf import content_terms
from modules.support_routing import Referral


ACCOUNT_REQUEST = re.compile(
    r"\b(?:account (?:number|id|details|status|holder)|(?:bill|account|credit) balance|"
    r"outstanding balance|amount due|payment history|(?:verification|security) code|"
    r"(?:my|our) (?:\w+ ){0,3}(?:account|balance|bill|credit|payment|pin|password))\b",
    re.IGNORECASE,
)
DEMO_HEADER = re.compile(r"^FICTIONAL TEST DOCUMENT\s+[-—]\s+NOT OFFICIAL \w+ POLICY\s*")
DEMO_FOOTER = " This document is for software testing only."
DEMO_QUESTION_CONTEXT = re.compile(r"\b(?:at home|basic steps|steps (?:can i|to) take)\b")
DEMO_TIME_OR_PLACE = re.compile(r"^(?:please\s+)?(?:when|where)\b", re.IGNORECASE)
SENTENCE_BOUNDARY = re.compile(r"(?<=[.!?])\s+")
SENSITIVE_PROMPT = re.compile(
    r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|\b[0-9]{8,}\b|"
    r"(?:\+?1[ -]?)?(?:\([0-9]{3}\)|\b[0-9]{3})[ -][0-9]{3}[ -][0-9]{4}\b|"
    r"\b[0-9]{3}-[0-9]{4}\b|"
    r"\b(?:account\s*(?:number|no\.?|id|#)|(?:phone|meter|customer|reference)\s*(?:number|no\.?|#)|"
    r"password|pin|otp|(?:security|verification) code)\s*(?:[:#=]|\bis\b)\s*\S|"
    r"\b\d{1,6}\s+[A-Za-z]+(?:\s+[A-Za-z]+){0,3}\s+(?:street|road|avenue|lane|drive|close)\b",
    re.IGNORECASE,
)
PRIVATE_ACCOUNT = re.compile(
    r"\b(?:my|our)\s+(?:\w+\s+){0,5}(?:account|balance|credit|payment|amount due|due date|"
    r"pin|password|charges|usage)\b|\b(?:what|how much)\s+(?:do|did)\s+(?:i|we)\s+owe\b|"
    r"\b(?:verification|security)\s+code\b|\b(?:my|our)\s+(?:\w+\s+){0,3}bill\b",
    re.IGNORECASE,
)
PRIVATE_IDENTIFIER_LOOKUP = re.compile(
    r"^(?:please\s+)?(?:what is|what['’]s|give me|show me|tell me|can you (?:give|show|tell) me)\s+"
    r"(?:(?:the|my|our)\s+)?(?:account|customer|service|meter)\s+(?:number|id)\b",
    re.IGNORECASE,
)
PUBLIC_BILL_HELP = re.compile(
    r"^(?:please\s+)?(?:where (?:can|do|should) (?:i|we) (?:find|see|locate)|"
    r"how (?:do|can|should) (?:i|we) (?:read|understand|interpret|pay))\b",
    re.IGNORECASE,
)
PUBLIC_EXTENSION = re.compile(
    r"^(?:please\s+)?(?:how (?:can|do|should) (?:i|we)|can (?:i|we)|where (?:can|do) (?:i|we))"
    r"\s+(?:get|ask for|request|arrange)\s+(?:an? )?(?:payment extension|more time to pay)\b"
    r"(?:\s+(?:on|for|to pay))?(?:\s+(?:my|our|a|an|the)(?:\s+[\w-]+){0,3}\s+bill)?\s*\??$",
    re.I,
)
TIME_QUESTION = re.compile(r"^(?:please\s+)?(?:when|what date|what time)\b", re.IGNORECASE)
TIME_EVIDENCE = re.compile(
    r"\b(?:daily|weekly|monthly|annually|yearly|monday|tuesday|wednesday|thursday|friday|"
    r"saturday|sunday|january|february|march|april|may \d|june|july|august|september|"
    r"october|november|december|\d+\s+(?:hours?|days?|weeks?|months?)|"
    r"(?:before|after|beginning of|start of|end of)\s+(?:the\s+)?(?:billing|service|payment)\s+"
    r"(?:date|period|cycle)|\d{1,4}[-/]\d{1,2}[-/]\d{1,4})\b",
    re.IGNORECASE,
)
AMOUNT_QUESTION = re.compile(r"^(?:please\s+)?how much\b", re.IGNORECASE)
AMOUNT_EVIDENCE = re.compile(r"(?:JMD|USD|J\$|US\$|\$)\s*\d", re.IGNORECASE)
RELATION_QUESTION = re.compile(
    r"^(?:please\s+)?how (?:does|can) (.+?) (?:affect|influence|change) (.+)$", re.IGNORECASE,
)
RELATION_EVIDENCE = re.compile(
    r"\b(?:increas(?:e[sd]?|ing)|reduc(?:e[sd]?|ing)|rais(?:e[sd]?|ing)|lower(?:s|ed|ing)?|"
    r"decreas(?:e[sd]?|ing)|affect(?:s|ed|ing)?)\b", re.IGNORECASE,
)
CLAUSE_BOUNDARY = re.compile(r"[;:—]|\b(?:but|whereas|however|although)\b", re.IGNORECASE)
NEGATED_RELATION = re.compile(r"\b(?:no|not|never|without|cannot|\w+n['’]t)\b", re.IGNORECASE)
OUTCOME_BOUNDARY = re.compile(r"[,()]|\b(?:after|because|before|from|in|under|when|while|with)\b", re.IGNORECASE)
PRODUCTION_WORD_FORMS = {
    "applications": "application",
    "apply": "application",
    "bills": "bill",
    "calculated": "calculate",
    "calculation": "calculate",
    "disconnected": "disconnection",
    "documents": "document",
    "estimated": "estimate",
    "estimation": "estimate",
    "interruptions": "interruption",
    "reconnect": "reconnection",
    "reporting": "report",
    "services": "service",
    "storing": "store",
}
PRODUCTION_WORD_PATTERN = re.compile(r"\b(?:" + "|".join(PRODUCTION_WORD_FORMS) + r")\b", re.IGNORECASE)


def normalize_production_search(text):
    """Align routine word forms for production ranking and evidence checks."""
    return PRODUCTION_WORD_PATTERN.sub(lambda match: PRODUCTION_WORD_FORMS[match[0].lower()], text)


def is_account_request(question, mode):
    """Keep demo decisions stable and permit public bill-reading questions in production."""
    if SENSITIVE_PROMPT.search(question):
        return True
    if mode == "demo":
        return ACCOUNT_REQUEST.search(question) is not None
    return bool(PRIVATE_IDENTIFIER_LOOKUP.match(question)) or (
        not (PUBLIC_BILL_HELP.match(question) or PUBLIC_EXTENSION.fullmatch(question))
        and bool(PRIVATE_ACCOUNT.search(question))
    )


class Source(TypedDict):
    passage_id: str
    document_id: str | None
    provider: str
    filename: str
    title: str | None
    page: int
    version: str | None
    source_type: str | None
    source_url: str | None
    approval_status: str
    score: float
    evidence: str
    source_origin: NotRequired[str]
    review_status: NotRequired[str]
    content_kind: NotRequired[str]
    source_section: NotRequired[str]
    score_kind: NotRequired[str]


class Response(TypedDict):
    answer: str
    found: bool
    reason: str | None
    sources: list[Source]
    mode: str
    referrals: NotRequired[list[Referral]]
    engine: NotRequired[str]


REFUSAL_MESSAGES = {
    "invalid_question": "Enter a question of up to 1,200 characters.",
    "invalid_provider": "Choose JPS, NWC, Flow or Digicel to ask a question.",
    "account_specific": "Eido cannot access customer accounts or retrieve private account information.",
    "knowledge_base_unavailable": "The knowledge base is temporarily unavailable.",
    "empty_knowledge_base": "There are no eligible sources for this provider in the current mode.",
    "no_relevance": "No relevant passage was found for this provider.",
    "below_threshold": "The available sources are too weakly related to answer this question.",
    "unsupported_question": "The available sources do not cover the details of this question.",
}


def refusal(reason, mode):
    answer = REFUSAL_MESSAGES[reason]
    if reason not in {"invalid_question", "invalid_provider"}:
        answer += " For service or account help, use your provider's official support channels."
    return Response(answer=answer, found=False, reason=reason, sources=[], mode=mode)


def supporting_excerpt(question, passage, mode, *, word_forms=True):
    """Require substantive query coverage before quoting a passage."""
    relation = RELATION_QUESTION.match(question)
    if mode == "demo":
        if DEMO_TIME_OR_PLACE.match(question):
            return ""
        question = DEMO_QUESTION_CONTEXT.sub("", question.lower())
        question_terms = set(content_terms(question)) - {"steps", "take"}
        evidence = DEMO_HEADER.sub("", passage).removesuffix(DEMO_FOOTER).strip()
        if not relation:
            if len(question_terms) >= 2 and question_terms <= set(content_terms(evidence)):
                return evidence
            return ""
        passage = evidence

    if relation:
        subject, outcome = (set(content_terms(part)) for part in relation.groups())
        if not subject - outcome or not outcome - subject:
            return ""
        for sentence in SENTENCE_BOUNDARY.split(passage.strip()):
            for clause in CLAUSE_BOUNDARY.split(sentence):
                if NEGATED_RELATION.search(clause):
                    continue
                for direction in RELATION_EVIDENCE.finditer(clause):
                    direct_outcome = OUTCOME_BOUNDARY.split(clause[direction.end():], maxsplit=1)[0]
                    if (subject <= set(content_terms(clause[:direction.start()]))
                            and outcome <= set(content_terms(direct_outcome))):
                        return clause.strip(" ,")
        return ""

    timing = TIME_QUESTION.match(question)
    amount = AMOUNT_QUESTION.match(question)
    if timing or amount:
        question = question[(timing or amount).end():]
    normalize = normalize_production_search if word_forms else str
    question_terms = set(content_terms(normalize(question)))
    if len(question_terms) < 2:
        return ""
    for sentence in SENTENCE_BOUNDARY.split(passage.strip()):
        if (timing and not TIME_EVIDENCE.search(sentence)) or (amount and not AMOUNT_EVIDENCE.search(sentence)):
            continue
        if question_terms <= set(content_terms(normalize(sentence))):
            return sentence
    return ""


def source_from_passage(passage, evidence, *, score=None):
    """Preserve provenance for a ranked statement or its linked neighbor."""
    source = Source(
        passage_id=passage["passage_id"], document_id=passage.get("document_id"), provider=passage["provider"],
        filename=passage["filename"], title=passage.get("title"), page=passage["page"], version=passage.get("version"),
        source_type=passage.get("source_type"), source_url=passage.get("source_url"),
        approval_status=passage["approval_status"], score=passage["score"] if score is None else score,
        evidence=evidence,
    )
    for key in ("source_origin", "review_status", "content_kind", "source_section", "score_kind"):
        if key in passage:
            source[key] = passage[key]
    return source


def build_response(question, ranked_passages, mode, threshold):
    """Cite only passages that meet both the score and evidence requirements."""
    if not ranked_passages:
        return refusal("no_relevance", mode)
    if ranked_passages[0]["score"] < threshold:
        return refusal("below_threshold", mode)

    sources = []
    for passage in ranked_passages:
        if passage["score"] < threshold:
            break
        evidence = supporting_excerpt(question, passage["text"], mode)
        if evidence:
            sources.append(source_from_passage(passage, evidence))
    if not sources:
        return refusal("unsupported_question", mode)

    heading = "Fictional demonstration content" if mode == "demo" else "From the approved sources"
    excerpts = "\n\n".join(dict.fromkeys(source["evidence"] for source in sources))
    return Response(
        answer=f"{heading}\n\n{excerpts}", found=True, reason=None, sources=sources, mode=mode
    )
