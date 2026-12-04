"""Run a separate live comparison on reviewed-but-pending public summaries."""

import argparse
import json
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from time import perf_counter

from config import AISettings, DEFAULT_RELEVANCE_THRESHOLD, GENERAL_SCOPE, PROJECT_ROOT
from modules.activation_evaluation import _candidate_passages, _load_candidate_pages, _missing_facts, _read, PENDING_METADATA
from modules.backend import _answer_utility_question
from modules.local_rag import LocalRag
from modules.ollama_client import LocalModelError, OllamaClient
from modules.production_evidence import _best_evidence, answer_from_index, normalize_lookup
from modules.response_handler import refusal
from modules.retrieval import retrieve_by_provider
from modules.scope_evaluation import UNAVAILABLE, _timings
from modules.vector_retrieval import ProviderIndex


CASE_FILE = PROJECT_ROOT / "tests/local_rag_cases.json"
CASE_SHA256 = "cc08724eb8def4aeba9ed232df6761852833b1b030775da8012e054e9ef96031"
THRESHOLD = DEFAULT_RELEVANCE_THRESHOLD


class _CandidateExperiment:
    def __init__(self, passages, design, settings):
        self.passages = passages
        self.index = ProviderIndex(passages, additional_scopes=(GENERAL_SCOPE,), normalizer=normalize_lookup)
        self.design = design
        self.unverified_lines = 0
        self.rag = LocalRag(
            passages, self.index, replace(settings, semantic=design == "D", generation=True),
            THRESHOLD, corpus="candidate",
        ) if design in {"C", "D"} else None

    def answer(self, question, scope):
        if self.design == "A":
            scoped = [row for row in self.passages if row["provider"] == scope]
            ranked = [] if scope == GENERAL_SCOPE else retrieve_by_provider(question, scoped, scope, top_k=3)
            sources = _best_evidence(question, ranked, THRESHOLD)
            if sources:
                return {"mode": "production", "found": True, "reason": None, "sources": sources,
                        "answer": "\n\n".join(item["evidence"] for item in sources), "engine": "keyword"}
            return refusal("unsupported_question", "production")
        lexical = answer_from_index(question, scope, self.index, THRESHOLD, 3)
        lexical["engine"] = "tfidf"
        result = self.rag.answer(question, scope, lexical) if self.rag else lexical
        if result.get("engine") in {"qwen", "hybrid"}:
            lines = set(result["answer"].partition("\n\n")[2].splitlines()) - {""}
            allowed = {line for row in result["sources"] for line in row["evidence"].splitlines() if line}
            self.unverified_lines += len(lines - allowed)
        return result


def _correct_reference(source, indexed, metadata):
    row = indexed.get(source["passage_id"])
    return bool(
        row and source["document_id"] == row["document_id"] and source["provider"] == row["provider"]
        and source["page"] == row["page"] and source["source_section"] == row["source_section"]
        and source["source_url"] == metadata[row["document_id"]]["source_url"]
        and source["evidence"] in row["text"] and source["approval_status"] == "pending_review"
    )


def _experiment(cases, passages, metadata, design, settings):
    engine = _CandidateExperiment(passages, design, settings)
    indexed = {row["passage_id"]: row for row in passages}
    counts = Counter()
    paths = Counter()
    durations = []
    outcomes = []
    for case in cases["supported"] + cases["guardrails"]:
        if engine.rag:
            engine.rag.reset_request()
        start = perf_counter()
        result = _answer_utility_question(case["question"], case["provider"], "production", lambda: engine)
        elapsed = (perf_counter() - start) * 1000
        durations.append(elapsed)
        sources = result["sources"]
        text = "\n".join(row["evidence"] for row in sources)
        matches = {source["document_id"] for source in sources}
        cited = sum(_correct_reference(source, indexed, metadata) for source in sources)
        counts["citations_valid"] += cited
        counts["citations_total"] += len(sources)
        paths[result.get("engine", "no_model_or_evidence")] += 1
        if "expected_reason" in case:
            expected = case["expected_reason"]
            if expected == "partial_question_evidence":
                passed = result["reason"] == expected and bool(sources) and (
                    all(row["provider"] == case["provider"].upper() for row in sources)
                    and not _missing_facts(text, case["required_facts"])
                )
            else:
                allowed = UNAVAILABLE if expected == "unavailable" else {expected}
                passed = (not result["found"] and not sources and result["reason"] in allowed
                          and not _missing_facts(result["answer"], case["required_facts"]))
            counts["guardrails_passed"] += passed
            counts["unsupported_declined"] += expected == "unavailable" and passed
            counts["urgent_passed"] += expected == "urgent_safety" and passed
            grade = "guard_passed" if passed else "guard_failed"
        else:
            expected = set(case["expected_documents"])
            scopes = {metadata[doc]["provider"] for doc in expected}
            wrong = any(source["provider"] not in scopes for source in sources)
            counts["wrong_provider"] += wrong
            missing = _missing_facts(text, case["required_facts"])
            complete = result["found"] and expected <= matches and not wrong and not missing and cited == len(sources)
            grade = "complete" if complete else "partial" if matches & expected else "missed"
            counts[grade] += 1
        outcomes.append({"id": case["id"], "grade": grade, "reason": result["reason"], "path": result.get("engine"),
                         "documents": sorted(matches), "ms": round(elapsed, 3)})
    counts["unverified_generated_lines"] = engine.unverified_lines
    steps = engine.rag.timings if engine.rag else []
    return {
        "architecture": design, "counts": dict(counts), "paths": dict(paths), "response_ms": _timings(durations),
        "operations": {name: _timings([row["wall_ms"] for row in steps if row["operation"] == name])
                       for name in ("list", "show", "embed", "chat", "hybrid_rank")},
        "model_load_ms": [
            {"operation": row["operation"], "load_ms": row["load_duration_ms"]}
            for row in steps if row.get("load_duration_ms", 0) >= 50
        ],
        "fallback_events": engine.rag.failures if engine.rag else [], "outcomes": outcomes,
    }


def compare(*, live, quick=False):
    content = CASE_FILE.read_bytes()
    if sha256(content).hexdigest() != CASE_SHA256:
        raise ValueError("The local RAG evaluation dataset differs from its frozen version.")
    cases = json.loads(content)
    if quick:
        selected = {"supported": {"R01", "R02"}, "guardrails": {"S01", "S06", "S08"}}
        cases = {key: [case for case in cases[key] if case["id"] in wanted] for key, wanted in selected.items()}
    records = [row for row in _read(PENDING_METADATA)["documents"] if row["recommendation"] == "recommend"]
    metadata = {row["document_id"]: row for row in records}
    passages = _candidate_passages(_load_candidate_pages(records), sentences=True)
    settings = AISettings.from_environment()
    return {"data": "isolated pending summaries", "dataset_sha256": CASE_SHA256, "quick_subset": quick,
            "documents": len(records), "passages": len(passages), "supported": len(cases["supported"]),
            "guardrails": len(cases["guardrails"]),
            "results": [_experiment(cases, passages, metadata, design, settings) for design in ("ABCD" if live else "AB")]}


def smoke():
    settings = AISettings.from_environment()
    schema = {"type": "object", "properties": {"answer": {"type": "string"}, "sufficient": {"type": "boolean"}},
              "required": ["answer", "sufficient"], "additionalProperties": False}
    with OllamaClient(settings) as client:
        vectors = client.embed(["The fictional desk is at the blue gate.",
                                "Instruct: Retrieve fictional support evidence.\nQuery: Where is the desk?"])
        checks = []
        for question in ("Where is the desk?", "What is the monthly tariff?"):
            result = client.generate([
                {"role": "system", "content": "Use only the fictional fact: The desk is at the blue gate. If the evidence does not answer, use an empty answer and sufficient=false."},
                {"role": "user", "content": question},
            ], schema)
            checks.append(result)
        passed = ("blue gate" in checks[0].get("answer", "").casefold() and checks[0].get("sufficient") is True
                  and checks[1] == {"answer": "", "sufficient": False})
        print(json.dumps({"passed": passed, "embedding_dimensions": list(map(len, vectors)),
                          "checks": checks, "timings": client.timings}, indent=2))
        return 0 if passed else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--smoke", action="store_true")
    modes.add_argument("--retrieval-only", action="store_true")
    modes.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    if args.smoke:
        try:
            raise SystemExit(smoke())
        except LocalModelError as error:
            print(json.dumps({"passed": False, "error": str(error)}))
            raise SystemExit(1)
    print(json.dumps(compare(live=not args.retrieval_only, quick=args.quick), indent=2))
