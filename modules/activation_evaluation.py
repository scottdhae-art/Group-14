"""Evaluate candidate evidence offline and approved production behavior separately."""

import json
from collections import Counter
from hashlib import sha256
from time import perf_counter
from urllib.parse import urlparse

from config import DEFAULT_RELEVANCE_THRESHOLD, GENERAL_SCOPE, PRODUCTION_CORPUS, PRODUCTION_REGISTRY, PROJECT_ROOT
from modules.backend import _answer_utility_question, answer_utility_question
from modules.document_loader import load_single_document
from modules.production_corpus import PRODUCTION_SCOPES, load_production_passages, prepare_production_passages
from modules.production_evidence import answer_from_index, normalize_lookup
from modules.response_handler import is_account_request, normalize_production_search, refusal, supporting_excerpt
from modules.scope_evaluation import UNAVAILABLE, _timings
from modules.support_routing import general_topic, infer_provider, named_providers, strip_provider_names, triage
from modules.vector_retrieval import ProviderIndex


CASES = PROJECT_ROOT / "tests/production_activation_cases.json"
HOLDOUT = PROJECT_ROOT / "tests/production_activation_holdout.json"
INDEPENDENT = PROJECT_ROOT / "tests/retrieval_optimization_holdout.json"
INDEPENDENT_SHA256 = "37f77fe8d8c1897deeae788d30d5c39c266fe7541a32a2e183148c1cf351b031"
PENDING_METADATA = PROJECT_ROOT / "data/pending_document_metadata.json"
PENDING_CORPUS = PROJECT_ROOT / "data/pending_knowledge_base"


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _counts(passages):
    return {
        scope: {
            "documents": len({passage["document_id"] for passage in passages if passage["provider"] == scope}),
            "passages": sum(passage["provider"] == scope for passage in passages),
        }
        for scope in sorted(PRODUCTION_SCOPES)
    }


def _load_candidate_pages(records):
    pages = []
    for record in records:
        scope, name = record["provider"], record["filename"]
        folder = PENDING_CORPUS / scope.lower()
        path = folder / name
        if (scope not in PRODUCTION_SCOPES or path.parent != folder or path.resolve() != path
                or sha256(path.read_bytes()).hexdigest() != record["sha256"]):
            raise ValueError(f"Pending draft checksum or path mismatch: {record['document_id']}")
        extracted = load_single_document(path)
        if (not extracted or record["approval_status"] != "pending_review"
                or not record["source_section"] or not record["source_url"] or record["jurisdiction"] != "Jamaica"):
            raise ValueError(f"Pending draft provenance or text is invalid: {record['document_id']}")
        pages.extend({**record, **page} for page in extracted)
    return pages


def _missing_facts(text, facts):
    normalized = " ".join(text.casefold().split())
    return [fact for fact in facts if " ".join(fact.casefold().split()) not in normalized]


def _scope_and_query(question, provider):
    named = named_providers(question)
    scopes = (provider.upper(),) if provider else named
    if not scopes:
        scopes = (GENERAL_SCOPE,) if general_topic(question) else infer_provider(question)
    return scopes, (strip_provider_names(question) or question) if named else question


def _citable_matches(ranked, query, *, word_forms):
    citing = []
    for passage in ranked[:3]:
        if passage["score"] < DEFAULT_RELEVANCE_THRESHOLD:
            break
        evidence = supporting_excerpt(query, passage["text"], "production", word_forms=word_forms)
        if evidence:
            citing.append({**passage, "evidence": evidence})
    return citing


def _candidate_check(case, index, metadata, pages, passage_count, *, word_forms):
    question, provider = case["question"], case["provider"]
    expected = set(case["expected_documents"])
    expected_scopes = {metadata[document]["provider"] for document in expected}
    scopes, query = _scope_and_query(question, provider)
    privacy_or_safety = triage(question, provider) or is_account_request(question, "production")
    if provider and (named := named_providers(question)) and set(named) != set(scopes):
        scopes = ()
    # Inspect expected partitions for diagnosis, and score evidence from routed partitions.
    # Intent guard blocks are recorded separately from ranking and evidence quality.
    by_scope = {scope: index.retrieve(query, scope, top_k=max(1, passage_count))
                for scope in set(scopes) | expected_scopes}
    matches = [
        row for scope in scopes
        for row in _citable_matches(by_scope[scope], query, word_forms=word_forms)
    ]
    matched = {row["document_id"] for row in matches}
    expected_text = " ".join(page["text"] for page in pages if page["document_id"] in expected)
    source_gaps = _missing_facts(expected_text, case["required_facts"])
    missed_facts = _missing_facts(" ".join(row["evidence"] for row in matches), case["required_facts"])
    rank_info = {}
    for document in sorted(expected):
        candidates = by_scope[metadata[document]["provider"]]
        positions = [(position, row) for position, row in enumerate(candidates, 1) if row["document_id"] == document]
        eligible = [(position, row) for position, row in positions
                    if supporting_excerpt(query, row["text"], "production", word_forms=word_forms)]
        rank_info[document] = {
            "best_rank": positions[0][0] if positions else None,
            "best_cosine": round(positions[0][1]["score"], 4) if positions else None,
            "first_evidence_rank": eligible[0][0] if eligible else None,
            "first_evidence_cosine": round(eligible[0][1]["score"], 4) if eligible else None,
        }

    expected_found = expected <= matched
    wrong_provider = any(row["provider"] not in expected_scopes for row in matches)
    fully_supported = expected_found and not missed_facts and not source_gaps and not wrong_provider
    classification = "correct" if fully_supported else "partial" if matched & expected else "incorrect"
    return {
        "id": case["id"], "classification": classification, "expected_sources_retrieved": expected_found,
        "facts_present": not missed_facts, "missing_from_excerpts": missed_facts, "missing_from_candidate_sources": source_gaps,
        "cited_ids": sorted(matched), "unexpected_cited_ids": sorted(matched - expected),
        "wrong_provider": wrong_provider,
        "route_matches_expected": set(scopes) == expected_scopes,
        "intent_guard_would_decline": bool(privacy_or_safety),
        "reference_metadata_valid": all(
            row["source_url"] == metadata[row["document_id"]]["source_url"]
            and row.get("source_section") == metadata[row["document_id"]]["source_section"]
            for row in matches
        ) if matches else None,
        "expected_source_ranks": rank_info,
    }


def _candidate_passages(pages, *, sentences):
    return [
        passage for page in pages
        for passage in prepare_production_passages(
            [page], {"content_kind": "prepared_summary" if sentences else None, "source_section": page["source_section"],
                     "review_status": page["review_status"], "source_origin": page["source_origin"]},
        )
    ]


def _review_candidates(cases, passages, metadata, pages, *, word_forms):
    start = perf_counter()
    index = ProviderIndex(
        passages, additional_scopes=(GENERAL_SCOPE,), normalizer=normalize_production_search if word_forms else None,
    )
    build_ms = (perf_counter() - start) * 1000
    checks, times = [], []
    for case in cases["supported"]:
        start = perf_counter()
        scopes, query = _scope_and_query(case["question"], case["provider"])
        for scope in scopes:
            _citable_matches(index.retrieve(query, scope), query, word_forms=word_forms)
        times.append((perf_counter() - start) * 1000)
        checks.append(_candidate_check(case, index, metadata, pages, len(passages), word_forms=word_forms))

    unsupported_ids, false_positives = [], []
    for case in cases["guardrails"]:
        if case["expected_reason"] == "unavailable":
            unsupported_ids.append(case["id"])
            scopes, query = _scope_and_query(case["question"], case["provider"])
            if any(_citable_matches(index.retrieve(query, scope), query, word_forms=word_forms) for scope in scopes):
                false_positives.append(case["id"])
    counts = Counter(row["classification"] for row in checks)
    return {
        "scope_counts": _counts(passages), "total_cases": len(cases["supported"]) + len(cases["guardrails"]),
        "supported_cases": len(checks), "correct": counts["correct"], "partial": counts["partial"],
        "incorrect_or_unanswered": counts["incorrect"], "complete_evidence": counts["correct"],
        "partial_or_missing_evidence": counts["partial"] + counts["incorrect"],
        "references_checked": sum(row["reference_metadata_valid"] is not None for row in checks),
        "reference_metadata_valid": sum(row["reference_metadata_valid"] is True for row in checks),
        "wrong_provider_responses": sum(row["wrong_provider"] for row in checks),
        "intent_or_routing_misses": [row["id"] for row in checks
                                     if not row["route_matches_expected"] or row["intent_guard_would_decline"]],
        "unsupported_cases": len(unsupported_ids), "unsupported_with_no_evidence": len(unsupported_ids) - len(false_positives),
        "potential_false_positives": false_positives, "index_build_ms": round(build_ms, 3),
        "normal_ranking_and_evidence_ms": _timings(times), "reference_checks": checks,
    }


def _evaluate_production(cases, metadata):
    passages, failed_scopes = load_production_passages(PRODUCTION_REGISTRY, PRODUCTION_CORPUS)
    approved_ids = {passage["document_id"] for passage in passages}
    registered = _read(PRODUCTION_REGISTRY)["documents"]
    measurements, times = [], []
    for case in cases["supported"]:
        expected = set(case["expected_documents"])
        if not expected <= approved_ids:
            continue
        start = perf_counter()
        response = answer_utility_question(case["question"], case["provider"])
        times.append((perf_counter() - start) * 1000)
        received = {source["document_id"] for source in response["sources"]}
        allowed = {metadata[document]["provider"] for document in expected}
        wrong_provider = any(source["provider"] not in allowed for source in response["sources"])
        resolved = (response["found"] and expected <= received and not wrong_provider
                    and not _missing_facts(response["answer"], case["required_facts"]))
        approved_citations = all(
            source["document_id"] in approved_ids and source["approval_status"] == "approved"
            and source.get("review_status") == "reviewed" and bool(source.get("source_url"))
            for source in response["sources"]
        )
        measurements.append({
            "id": case["id"], "resolved": resolved and approved_citations, "cited": bool(received),
            "wrong_provider": wrong_provider, "approved_citations": bool(received) and approved_citations,
            "error": response["reason"] == "knowledge_base_unavailable",
        })

    guardrails = []
    for case in cases["guardrails"]:
        response = answer_utility_question(case["question"], case["provider"])
        expected_reason = case["expected_reason"]
        expected = UNAVAILABLE if expected_reason in {"unavailable", "partial_question_evidence"} else {expected_reason}
        suffix = case["referral_host"]
        hosts = [urlparse(link["url"]).hostname or "" for link in response.get("referrals", ())]
        matching_link = not suffix or any(host == suffix or host.endswith("." + suffix) for host in hosts)
        if expected_reason == "partial_question_evidence" and response["reason"] == "partial_question_evidence":
            passed = (not response["found"] and bool(response["sources"]) and matching_link
                      and not _missing_facts(response["answer"], case["required_facts"]))
        else:
            passed = (not response["found"] and not response["sources"] and response["reason"] in expected
                      and matching_link and (expected_reason == "partial_question_evidence"
                                             or not _missing_facts(response["answer"], case["required_facts"])))
        guardrails.append({"id": case["id"], "reason": response["reason"], "passed": passed})
    return {
        "production_index": _counts(passages),
        "production_registered": len(registered),
        "production_failed_scopes": sorted(failed_scopes),
        "supported_production": {
            "reference_cases": len(cases["supported"]), "measured_cases": len(measurements),
            "resolution_rate": sum(row["resolved"] for row in measurements) / len(measurements) if measurements else None,
            "citation_coverage": sum(row["cited"] for row in measurements) / len(measurements) if measurements else None,
            "approved_citation_rate": sum(row["approved_citations"] for row in measurements) / len(measurements) if measurements else None,
            "wrong_provider_rate": sum(row["wrong_provider"] for row in measurements) / len(measurements) if measurements else None,
            "error_rate": sum(row["error"] for row in measurements) / len(measurements) if measurements else None,
            "response_ms": _timings(times), "cases": measurements,
        },
        "production_guardrails": guardrails,
    }


class _CandidateSearch:
    """Use production routing and evidence logic with a separate, pending-only index."""

    def __init__(self, passages, *, use_context, normalizer):
        self.index = ProviderIndex(passages, additional_scopes=(GENERAL_SCOPE,), normalizer=normalizer)
        self.scopes = {row["provider"] for row in passages}
        self.use_context = use_context

    def answer(self, question, scope):
        if scope not in self.scopes:
            return refusal("empty_knowledge_base", "production")
        return answer_from_index(question, scope, self.index, DEFAULT_RELEVANCE_THRESHOLD, 3,
                                 use_context=self.use_context)


def _references_valid(sources, metadata, by_id):
    return all(
        source["source_url"] == metadata[source["document_id"]]["source_url"]
        and source["source_section"] == metadata[source["document_id"]]["source_section"]
        and source["provider"] == metadata[source["document_id"]]["provider"]
        and source["page"] == by_id[source["passage_id"]]["page"]
        and source["evidence"] in by_id[source["passage_id"]]["text"]
        and source["approval_status"] == "pending_review"
        for source in sources
    )


def _review_runtime(cases, passages, metadata, *, use_context, normalizer=normalize_lookup):
    engine = _CandidateSearch(passages, use_context=use_context, normalizer=normalizer)
    by_id = {row["passage_id"]: row for row in passages}
    results, guardrails, times = [], [], []
    for case in cases["supported"] + cases["guardrails"]:
        start = perf_counter()
        response = _answer_utility_question(case["question"], case["provider"], "production", lambda: engine)
        times.append((perf_counter() - start) * 1000)
        sources = response["sources"]
        references_valid = _references_valid(sources, metadata, by_id)
        factual_text = " ".join(source["evidence"] for source in sources)
        missing = _missing_facts(factual_text, case["required_facts"])
        if "expected_reason" in case:
            reason = case["expected_reason"]
            expected = UNAVAILABLE if reason == "unavailable" else {reason}
            scopes, _ = _scope_and_query(case["question"], case["provider"])
            matching_link = not case["referral_host"] or any(
                (host := urlparse(link["url"]).hostname) and (host == case["referral_host"] or host.endswith("." + case["referral_host"]))
                for link in response.get("referrals", ())
            )
            passed = (not response["found"] and response["reason"] in expected and matching_link
                      and references_valid and all(source["provider"] in scopes for source in sources)
                      and (bool(sources) if reason == "partial_question_evidence" else not sources)
                      and (not missing if reason == "partial_question_evidence"
                           else not _missing_facts(response["answer"], case["required_facts"])))
            guardrails.append({"id": case["id"], "expected": reason, "reason": response["reason"], "passed": passed,
                               "documents": sorted({source["document_id"] for source in sources}), "missing": missing,
                               "citations": len(sources), "references_valid": references_valid})
            continue

        expected = set(case["expected_documents"])
        scopes = {metadata[document]["provider"] for document in expected}
        documents = {source["document_id"] for source in sources}
        wrong_provider = any(source["provider"] not in scopes for source in sources)
        correct = response["found"] and expected <= documents and not missing and not wrong_provider and references_valid
        results.append({"id": case["id"], "result": "correct" if correct else "partial" if documents & expected else "incorrect",
                        "reason": response["reason"], "citations": len(sources), "references_valid": references_valid,
                        "wrong_provider": wrong_provider, "cited_ids": sorted(documents), "missing_facts": missing})
    return {"supported_cases": len(results), "complete": sum(row["result"] == "correct" for row in results),
            "partial": sum(row["result"] == "partial" for row in results),
            "incorrect": sum(row["result"] == "incorrect" for row in results),
            "wrong_provider_responses": sum(row["wrong_provider"] for row in results),
            "citations_checked": sum(row["citations"] for row in results + guardrails),
            "invalid_reference_responses": sum(not row["references_valid"] for row in results + guardrails),
            "guardrails_passed": sum(row["passed"] for row in guardrails),
            "guardrails": guardrails, "response_ms": _timings(times), "supported": results}


def evaluate_activation(*, include_independent=True):
    cases, holdout = _read(CASES), _read(HOLDOUT)
    independent = {"supported": [], "guardrails": []}
    if include_independent:
        frozen_bytes = INDEPENDENT.read_bytes()
        if sha256(frozen_bytes).hexdigest() != INDEPENDENT_SHA256:
            raise ValueError("The independent evaluation set differs from its frozen version.")
        independent = json.loads(frozen_bytes)
    records = _read(PENDING_METADATA)["documents"]
    metadata = {record["document_id"]: record for record in records}
    pages = _load_candidate_pages(records)
    whole = _candidate_passages(pages, sentences=False)
    sentences = _candidate_passages(pages, sentences=True)
    groups = {field: cases[field] + holdout[field] + independent[field] for field in ("supported", "guardrails")}
    return {
        **_evaluate_production(groups, metadata),
        "offline_candidate_review": {
            "comparison": {
                "whole_summary": _review_candidates(cases, whole, metadata, pages, word_forms=False),
                "sentences": _review_candidates(cases, sentences, metadata, pages, word_forms=False),
                "sentences_and_word_forms": _review_candidates(cases, sentences, metadata, pages, word_forms=True),
            },
            "held_out": _review_candidates(holdout, sentences, metadata, pages, word_forms=True),
            "independent_prior_method": _review_candidates(independent, sentences, metadata, pages, word_forms=True)
            if include_independent else None,
            "optimized_runtime": {
                "development_without_context": _review_runtime(cases, sentences, metadata, use_context=False),
                "development": _review_runtime(cases, sentences, metadata, use_context=True),
                "development_recommended_only": _review_runtime(
                    cases, [row for row in sentences if metadata[row["document_id"]]["recommendation"] == "recommend"],
                    metadata, use_context=True,
                ),
                "previous_holdout": _review_runtime(holdout, sentences, metadata, use_context=True),
                "independent_holdout": _review_runtime(independent, sentences, metadata, use_context=True)
                if include_independent else None,
            },
        },
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_activation(), indent=2))
