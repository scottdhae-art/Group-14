"""Build extractive answers and structured refusals from ranked evidence."""

import re
from typing import TypedDict

from modules.tfidf import content_terms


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


class Response(TypedDict):
    answer: str
    found: bool
    reason: str | None
    sources: list[Source]
    mode: str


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


def supporting_excerpt(question, passage, mode):
    """Require substantive query coverage before quoting a passage."""
    if mode == "demo":
        if DEMO_TIME_OR_PLACE.match(question):
            return ""
        question = DEMO_QUESTION_CONTEXT.sub("", question.lower())
        question_terms = set(content_terms(question)) - {"steps", "take"}
        evidence = DEMO_HEADER.sub("", passage).removesuffix(DEMO_FOOTER).strip()
        if len(question_terms) >= 2 and question_terms <= set(content_terms(evidence)):
            return evidence
        return ""

    question_terms = set(content_terms(question))
    if len(question_terms) < 2:
        return ""
    for sentence in SENTENCE_BOUNDARY.split(passage.strip()):
        if question_terms <= set(content_terms(sentence)):
            return sentence
    return ""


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
            sources.append(Source(
                passage_id=passage["passage_id"],
                document_id=passage.get("document_id"),
                provider=passage["provider"],
                filename=passage["filename"],
                title=passage.get("title"),
                page=passage["page"],
                version=passage.get("version"),
                source_type=passage.get("source_type"),
                source_url=passage.get("source_url"),
                approval_status=passage["approval_status"],
                score=passage["score"],
                evidence=evidence,
            ))
    if not sources:
        return refusal("unsupported_question", mode)

    heading = "Fictional demonstration content" if mode == "demo" else "From the approved sources"
    excerpts = "\n\n".join(dict.fromkeys(source["evidence"] for source in sources))
    return Response(
        answer=f"{heading}\n\n{excerpts}", found=True, reason=None, sources=sources, mode=mode
    )
