"""Compare both retrievers and measure refusal on the frozen M2 dataset."""

import argparse
import json
import platform
from pathlib import Path

from config import DEFAULT_RELEVANCE_THRESHOLD
from modules.backend import EidoBackend
from modules.baseline_integrity import verify_baseline_integrity
from modules.evaluation_export import export_evaluation_report
from modules.evaluation_runner import (
    load_evaluation_dataset,
    prepare_evaluation_passages,
    run_evaluation,
)
from modules.vector_retrieval import ProviderIndex


CANDIDATE_THRESHOLDS = (0.0, 0.2, 0.3, DEFAULT_RELEVANCE_THRESHOLD, 0.38, 0.45, 0.55, 0.65)


def refusal_metrics(expected, predicted):
    """Measure accepted support requests and correct refusals separately."""
    outcomes = list(zip(expected, predicted, strict=True))
    metrics = {
        "supported_accepted": outcomes.count((True, True)),
        "supported_refused": outcomes.count((True, False)),
        "unsupported_accepted": outcomes.count((False, True)),
        "unsupported_refused": outcomes.count((False, False)),
    }
    supported = metrics["supported_accepted"] + metrics["supported_refused"]
    unsupported = metrics["unsupported_accepted"] + metrics["unsupported_refused"]
    return {
        **metrics,
        "supported_acceptance_rate": metrics["supported_accepted"] / supported if supported else None,
        "unsupported_refusal_rate": metrics["unsupported_refused"] / unsupported if unsupported else None,
        "accuracy": sum(actual == decision for actual, decision in outcomes) / len(outcomes)
        if outcomes else None,
    }


def compare_retrievers():
    if not verify_baseline_integrity()["integrity_passed"]:
        raise RuntimeError("Restore the frozen baseline inputs before running the comparison.")

    dataset = load_evaluation_dataset()
    questions = dataset["questions"]
    passages = prepare_evaluation_passages(dataset)
    index = ProviderIndex(passages)

    def retrieve(question, _passages, provider, top_k):
        return index.retrieve(question, provider, top_k=top_k)

    keyword = run_evaluation()
    tfidf = run_evaluation(retrieval_function=retrieve, algorithm_name="tfidf_cosine")
    expected = [question["expected_action"] == "answer" for question in questions]
    scores = [row["highest_score"] for row in tfidf["results"]]

    sweep = []
    selected_responses = []
    for threshold in CANDIDATE_THRESHOLDS:
        backend = EidoBackend(passages, mode="demo", threshold=threshold, top_k=dataset["top_k"])
        responses = [backend.answer(question["question"], question["provider"]) for question in questions]
        sweep.append({
            "threshold": threshold,
            "score_only": refusal_metrics(expected, [score > 0 and score >= threshold for score in scores]),
            "full_backend": refusal_metrics(expected, [response["found"] for response in responses]),
        })
        if threshold == DEFAULT_RELEVANCE_THRESHOLD:
            selected_responses = responses

    comparison = {
        "dataset_name": dataset["dataset_name"],
        "dataset_version": dataset["dataset_version"],
        "total_passages": len(passages),
        "environment": {"python": platform.python_version(), "system": platform.system()},
        "retrieval_latency_scope": "Query retrieval with a prebuilt TF-IDF index and in-memory passages.",
        "retrieval": {"keyword": keyword["summary"], "tfidf_cosine": tfidf["summary"]},
        "keyword_retrieval_decision_proxy": refusal_metrics(
            expected, [row["retrieved_count"] > 0 for row in keyword["results"]]
        ),
        "threshold_evaluation": "Thresholds were selected and evaluated on this same dataset.",
        "default_threshold": DEFAULT_RELEVANCE_THRESHOLD,
        "threshold_sweep": sweep,
        "decisions": [
            {
                "question_id": question["question_id"],
                "expected_action": question["expected_action"],
                "accepted": response["found"],
                "refusal_reason": response["reason"],
                "cited_passage_ids": [source["passage_id"] for source in response["sources"]],
            }
            for question, response in zip(questions, selected_responses, strict=True)
        ],
    }
    return tfidf, comparison


def export_comparison(output_directory):
    tfidf, comparison = compare_retrievers()
    directory = Path(output_directory)
    comparison_path = directory / "tfidf_comparison.json"
    if comparison_path.exists():
        raise FileExistsError(f"Comparison already exists in {directory}.")
    export_evaluation_report(tfidf, output_directory=directory)
    with comparison_path.open("x", encoding="utf-8") as file:
        json.dump(comparison, file, indent=2)
        file.write("\n")
    return comparison_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    print(export_comparison(parser.parse_args().output_dir))
