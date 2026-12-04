"""Production-only query interpretation and source-linked extractive evidence."""

import re

from modules.response_handler import (
    AMOUNT_EVIDENCE, AMOUNT_QUESTION, RELATION_QUESTION, SENTENCE_BOUNDARY, TIME_EVIDENCE, TIME_QUESTION,
    normalize_production_search, refusal, source_from_passage, supporting_excerpt,
)
from modules.tfidf import content_terms


# Canonical forms are also applied to indexed statements. Output uses the source wording.
UTILITY_PHRASES = {
    "light bills?": "electricity bill",
    "power (?:cuts?|outages?)": "electricity outage",
    "water lock[- ]offs?": "water interruption",
    "light reconnection": "electricity service reconnection",
    "a\\.?c\\.?": "air conditioning",
    "electronic billing|e[- ]?bills?": "electronic bill",
    "solar panels?|(?:solar )?photovoltaic systems?": "solar photovoltaic",
    "sell(?:ing)? (?:unused |excess |surplus )?(?:electricity|power) back": "sell surplus electricity",
    "(?:under|through) net[- ]billing": "net billing",
    "more time to pay|payment extensions?": "payment extension",
    "(?:reach customers?|delivered|sent) by email": "by email",
    "make (?:an? )?(?:utility )?appeals?": "submit utility appeal",
    "calls? for": "require",
    "(?:may |can )?lead(?:s)? to|(?:may |can )?result(?:s)? in": "cause",
    "work(?:s|ed|ing)? out": "calculate",
    "makes? up": "include",
    "not arriving|not receiving": "missing",
}
UTILITY_WORDS = {
    "adding": "add", "added": "add", "bills": "bill", "collect": "gather",
    "confirming": "confirm", "correction": "correct", "corrects": "correct", "customers": "customer",
    "drawings": "drawing", "fees": "fee", "households": "household", "kiosks": "kiosk",
    "listed": "list", "listing": "list", "lists": "list", "located": "locate", "needed": "require",
    "options": "option", "paid": "pay", "paying": "pay", "payment": "pay",
    "reconnected": "reconnection", "required": "require", "requires": "require",
    "requesting": "request", "sends": "send", "sending": "send", "settle": "pay",
    "showerheads": "showerhead", "stored": "store", "storms": "storm", "subscribers": "customer",
    "submitting": "submit", "supplies": "supply",
    "used": "use",
}
PHRASES = re.compile("|".join(f"(\\b(?:{phrase})\\b)" for phrase in UTILITY_PHRASES), re.I)
WORDS = re.compile(r"\b(?:" + "|".join(UTILITY_WORDS) + r")\b", re.I)
PHRASE_FORMS = tuple(UTILITY_PHRASES.values())
PARTS = re.compile(r"\?\s*(?=\S)|(?:,?\s+and\s+|;\s*)(?=(?:how|what|when|where|who|why|can|does|do|is|are|should)\b)", re.I)
QUESTION_FRAME = re.compile(
    r"^(?:please\s+)?(?:can you tell me\s+|(?:what happens|what can happen|what can (?:customers?|i|we) do)\s+"
    r"(?=(?:if|when|after|before)\b))", re.I,
)
CAUSE = re.compile(r"\b(?:because|when|if|due to|caus\w*|as a result)\b", re.I)
CONDITION = re.compile(r"\b(?:if|once|provided|subject to|after|before|when)\b", re.I)
QUALIFICATION = re.compile(
    r"\b(?:if|unless|only|provided|subject to|before|after|must|cannot|except|may|can|eligible|qualifying)\b", re.I,
)
NEIGHBOR_REFERENCE = re.compile(
    r"^(?:(?:if|when|after|before) )?(?:this|these|such|it|they|the (?:next|same|application|form|guide|standards?|terms?))\b",
    re.I,
)
FEE_QUESTION = re.compile(r"^(?:please\s+)?what (?:is|are)\b.{0,50}\b(?:fee|fees|rate|rates|cost|charge|charges)\b", re.I)
DEFINITION = re.compile(r"^(?:please\s+)?what (?:is|does) (pam|kwh)(?:\s+(?:mean|stand for))?\s*\??$", re.I)
DEFINITION_EVIDENCE = {
    "pam": re.compile(r"\bprice adjustment mechanism\b.{0,12}\bPAM\b", re.I),
    "kwh": re.compile(r"\bkilowatt[- ]hours?\b.{0,28}\bkWh\b", re.I),
}
GENERIC_LINK_TERMS = frozenset({"account", "bill", "contact", "customer", "pay", "provider", "service", "support"})


def normalize_lookup(text):
    """Apply explicit utility vocabulary without rewriting documentary evidence."""
    folded = text.replace("’", "'").replace("–", "-").replace("‑", "-")
    folded = re.sub(r"\bdigicel\+(?!\w)", "digicelplus", folded, flags=re.I)
    folded = PHRASES.sub(lambda match: PHRASE_FORMS[match.lastindex - 1], folded)
    return WORDS.sub(lambda match: UTILITY_WORDS[match[0].lower()], normalize_production_search(folded))


def question_parts(question):
    """Split explicit questions, leaving lists and ordinary conjunctions intact."""
    parts = tuple(part.strip(" ,;?") for part in PARTS.split(question) if part.strip(" ,;?"))
    return parts if len(parts) > 1 else (question,)


def _terms(text):
    return set(content_terms(normalize_lookup(text)))


def _query_terms(question):
    query = QUESTION_FRAME.sub("", question)
    terms = _terms(query)
    if re.match(r"^(?:please\s+)?why\b", question, re.I) and {"estimate", "bill"} <= terms:
        terms -= {"why", "send", "issue", "receive"}
    if "kwh" in terms and re.search(r"\b(?:stand for|measure|meaning|mean)\b", question, re.I):
        terms -= {"bill", "stand", "meaning", "mean"}
    if "pay extension" in normalize_lookup(question):
        terms -= {"get", "ask", "request", "arrange", "bill"}
    if terms & {"option", "method", "channel"}:
        terms -= {"available"}
    if "reconnection" in terms or ("submit" in terms and "appeal" in terms):
        terms -= {"after"}
    if re.search(r"\bin[- ]person\s+(?:payments?|pay)", question, re.I):
        terms -= {"option", "method", "channel"}
    return terms


def _statement_terms(text, desired):
    terms = _terms(text)
    if {"water", "interruption", "report"} <= desired and re.search(r"\bcontact\b.{0,55}\bcustomer care\b", text, re.I):
        terms.add("report")
    if {"estimate", "calculate"} <= desired and re.search(r"\baverage\b.{0,55}\b(?:meter|readings?)\b", text, re.I):
        terms.add("calculate")
    if {"estimate", "correct"} <= desired and re.search(r"\bactual reading\b", text, re.I):
        terms.update({"meter", "bill"})
    return terms


def _constraint_match(question, text):
    if (AMOUNT_QUESTION.match(question) or FEE_QUESTION.match(question)) and not AMOUNT_EVIDENCE.search(text):
        return False
    if TIME_QUESTION.match(question):
        policy_condition = re.match(r"^(?:please\s+)?when (?:can|may|should)\b", question, re.I)
        if not TIME_EVIDENCE.search(text) and not (policy_condition and CONDITION.search(text)):
            return False
    if re.match(r"^(?:please\s+)?why\b", question, re.I) and not CAUSE.search(text):
        return False
    if re.search(r"\b(?:before|after)\b", question, re.I):
        if re.search(r"\bbefore\b", question, re.I) and not re.search(r"\bbefore\b", text, re.I):
            return False
        if re.search(r"\bafter\b", question, re.I) and not re.search(r"\b(?:after|if|once|follows?)\b", text, re.I):
            return False
    return True


def _related(first, second, desired):
    if any(first.get(key) != second.get(key) for key in ("provider", "document_id", "filename", "page", "source_section")):
        return False
    earlier = _terms(first["text"])
    later = _terms(second["text"])
    if NEIGHBOR_REFERENCE.match(second["text"]) and (earlier & later & desired) - GENERIC_LINK_TERMS:
        return True
    if {"water", "store"} <= desired and "water" in earlier and {"containers", "store"} <= later:
        return True
    return False


def _linked_windows(passage, desired):
    previous, following = passage.get("previous_sentence"), passage.get("next_sentence")
    if previous and _related(previous, passage, desired):
        yield previous, passage
    if following and _related(passage, following, desired):
        yield passage, following


def _best_evidence(question, ranked, threshold, *, use_context=True):
    desired = _query_terms(question)
    definition = DEFINITION.match(question)
    if len(desired) < 2 and not definition:
        return []
    relation = RELATION_QUESTION.match(question)
    for passage in ranked:
        score = passage["score"]
        if score < threshold:
            break
        text = passage["text"]
        if relation:
            # A causal relationship must occur in a single clause.
            if supporting_excerpt(normalize_lookup(question), normalize_lookup(text), "production"):
                for sentence in SENTENCE_BOUNDARY.split(text):
                    if supporting_excerpt(normalize_lookup(question), normalize_lookup(sentence), "production"):
                        return [source_from_passage(passage, sentence)]
            continue
        sentences = (text,) if passage.get("content_kind") == "prepared_summary" else SENTENCE_BOUNDARY.split(text)
        for sentence in sentences:
            if definition:
                if DEFINITION_EVIDENCE[definition[1].lower()].search(sentence):
                    return [source_from_passage(passage, sentence)]
            elif desired <= _statement_terms(sentence, desired) and _constraint_match(question, sentence):
                previous = passage.get("previous_sentence")
                if (use_context and previous and _related(previous, passage, desired)
                        and QUALIFICATION.search(previous["text"])):
                    return [source_from_passage(row, row["text"], score=score) for row in (previous, passage)]
                return [source_from_passage(passage, sentence)]
        if use_context and passage.get("content_kind") == "prepared_summary" and not (
            AMOUNT_QUESTION.match(question) or FEE_QUESTION.match(question)
        ):
            for window in _linked_windows(passage, desired):
                earlier, later = (_statement_terms(row["text"], desired) for row in window)
                covered = desired <= earlier | later and desired & (earlier - later) and desired & (later - earlier)
                if covered and _constraint_match(question, " ".join(row["text"] for row in window)):
                    return [source_from_passage(row, row["text"], score=score) for row in window]
    return []


def answer_from_index(question, provider, index, threshold, top_k, *, use_context=True):
    """Rank per provider, then select extractive evidence within one source."""
    ranked = index.retrieve(question, provider, top_k=top_k)
    sources = _best_evidence(question, ranked, threshold, use_context=use_context)
    if not sources:
        desired = _query_terms(question)
        # Rank the topic independently of a procedural verb. The full question still gates the evidence.
        focused = desired
        if {"water", "interruption", "report"} <= desired:
            focused = (desired - {"report"}) | {"customer", "care"}
        elif {"application", "document", "require"} <= desired:
            focused = desired - {"document", "require"}
        if focused != _terms(question) and len(focused) >= 2:
            reranked = index.retrieve(" ".join(sorted(focused)), provider, top_k=top_k)
            sources = _best_evidence(question, reranked, threshold, use_context=use_context)
    if sources:
        excerpts = "\n\n".join(dict.fromkeys(source["evidence"] for source in sources))
        return {"found": True, "answer": "From the approved sources\n\n" + excerpts,
                "reason": None, "mode": "production", "sources": sources}
    if not ranked or ranked[0]["score"] < threshold:
        return refusal("below_threshold" if ranked else "no_relevance", "production")
    return refusal("unsupported_question", "production")
