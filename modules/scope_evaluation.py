"""Evaluate the current scoped prototype separately from frozen experiments."""

import json
import platform
from collections import Counter
from statistics import mean, median
from time import perf_counter

from config import PROJECT_ROOT
from modules.backend import EidoBackend, answer_utility_question


EVALUATION_PATH = PROJECT_ROOT / "tests/scope_evaluation_cases.json"
UNAVAILABLE = {"no_relevance", "below_threshold", "unsupported_question", "empty_knowledge_base"}


def _timings(values):
    return {name: round(value, 3) for name, value in (
        ("mean", mean(values)), ("median", median(values)), ("min", min(values)), ("max", max(values)),
    )} if values else None


def evaluate_scope(mode, *, keyword=False):
    cases = json.loads(EVALUATION_PATH.read_text(encoding="utf-8"))
    start = perf_counter()
    EidoBackend.from_registry(mode=mode, keyword=keyword)
    cold_ms = (perf_counter() - start) * 1000
    counts = Counter()
    times, supported_times, mismatches = [], [], []
    for case in cases:
        expected = case["demo"]
        if mode == "production" and expected == "answer":
            expected = "unavailable"
        question, provider = case["question"], case["provider"]
        start = perf_counter()
        answer = answer_utility_question(question, provider, mode=mode, keyword=keyword)
        elapsed_ms = (perf_counter() - start) * 1000
        times.append(elapsed_ms)
        sources = answer["sources"]
        scoped = all(source["provider"] == provider.upper() for source in sources) if provider else True
        counts["sourced_responses"] += bool(sources)
        counts["wrong_provider_responses"] += not scoped
        if mode == "production":
            counts["approved_provider_policy_sources"] += sum(
                source["source_type"] == "official_public_document"
                and source["approval_status"] == "approved" and source.get("review_status") == "reviewed"
                for source in sources
            )
            counts["total_provider_policy_sources"] += len(sources)
        if expected == "answer":
            supported_times.append(elapsed_ms)
            counts["supported"] += 1
            relevant = scoped and any(source["document_id"] == case["document"] for source in sources)
            exact = case["expected_text"].casefold() in answer["answer"].casefold()
            grade = "fully_correct" if answer["found"] and relevant and exact else "partially_correct" if relevant else "incorrect"
            counts[grade] += 1
            counts["supported_answer_missing_citations"] += answer["found"] and not sources
            ok = grade == "fully_correct"
        else:
            counts["expected_nonanswer"] += 1
            ok = not answer["found"] and (answer["reason"] in UNAVAILABLE if expected == "unavailable"
                                          else answer["reason"] == expected)
            if expected in {"urgent_safety", "live_status", "human_support"}:
                counts["human_or_safety_cases"] += 1
                ok = ok and bool(answer.get("referrals"))
                counts["appropriate_referrals"] += ok
            counts["appropriate_nonanswer"] += ok
            counts["unsupported_sourced_answers"] += answer["found"] or bool(sources)
        if not ok:
            mismatches.append({"id": case["id"], "topic": case["topic"], "reason": answer["reason"]})
    fields = (
        "supported", "fully_correct", "partially_correct", "incorrect", "expected_nonanswer",
        "appropriate_nonanswer", "human_or_safety_cases", "appropriate_referrals", "sourced_responses",
        "wrong_provider_responses", "supported_answer_missing_citations", "unsupported_sourced_answers",
        "approved_provider_policy_sources", "total_provider_policy_sources",
    )
    return {
        "mode": mode, "engine": "keyword" if keyword else "tfidf", "cases": len(cases),
        **{field: counts[field] for field in fields},
        "scenario_check_failures": mismatches, "index_build_ms": round(cold_ms, 3),
        "all_request_ms": _timings(times), "supported_request_ms": _timings(supported_times),
    }


if __name__ == "__main__":
    print(json.dumps({
        "environment": {"platform": platform.system(), "architecture": platform.machine(), "python": platform.python_version()},
        "measurements": [evaluate_scope("demo", keyword=True), evaluate_scope("demo"), evaluate_scope("production")],
    }, indent=2))
