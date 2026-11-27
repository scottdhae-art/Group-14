import json
import time

from pathlib import Path

from modules.document_loader import (
    load_approved_documents,
    split_into_passages
)

from modules.retrieval import retrieve_by_provider

from modules.evaluation import evaluate_question


# ==================================================
# 1. LOAD EVALUATION DATASET
# ==================================================

def load_evaluation_dataset(
    dataset_path="tests/test_questions.json"
):
    """
    Load the labelled evaluation dataset.
    """

    dataset_path = Path(dataset_path)

    if not dataset_path.is_file():

        raise FileNotFoundError(
            f"Evaluation dataset not found: {dataset_path}"
        )

    with dataset_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        dataset = json.load(file)

    if not isinstance(dataset, dict):

        raise ValueError(
            "Evaluation dataset must be a dictionary."
        )

    if "questions" not in dataset:

        raise ValueError(
            "Dataset is missing its questions field."
        )

    if not isinstance(dataset["questions"], list):

        raise ValueError(
            "Questions must be stored in a list."
        )

    if not dataset["questions"]:

        raise ValueError(
            "Evaluation dataset contains no questions."
        )

    if len(dataset["questions"]) != dataset["total_questions"]:

        raise ValueError(
            "Dataset question count does not match."
        )

    return dataset


# ==================================================
# 2. PREPARE EVALUATION CORPUS
# ==================================================

def prepare_evaluation_passages(dataset):
    """
    Load documents and generate passages using
    the dataset's specified configuration.
    """

    documents = load_approved_documents(
        test_mode=dataset["test_mode"]
    )

    # Restrict the prototype evaluation to
    # fictional test documents.

    documents = [
        document
        for document in documents
        if document["source_type"] == dataset["corpus_type"]
    ]

    passages = split_into_passages(
        documents,
        chunk_size=dataset["chunk_size"],
        overlap=dataset["overlap"]
    )

    if not passages:

        raise ValueError(
            "No evaluation passages are available."
        )

    return passages


# ==================================================
# 3. VALIDATE GROUND TRUTH
# ==================================================

def validate_ground_truth(questions, passages):
    """
    Verify that relevant passage IDs exist and
    belong to the correct utility provider.
    """

    passage_lookup = {
        passage["passage_id"]: passage["provider"]
        for passage in passages
    }

    if len(passage_lookup) != len(passages):

        raise ValueError(
            "Duplicate passage IDs detected."
        )

    question_ids = set()

    for question in questions:

        question_id = question["question_id"]

        if question_id in question_ids:

            raise ValueError(
                f"Duplicate question ID: {question_id}"
            )

        question_ids.add(question_id)

        expected_action = question["expected_action"]

        relevant_ids = question["relevant_passage_ids"]

        if expected_action not in {"answer", "decline"}:

            raise ValueError(
                f"Invalid expected action: {question_id}"
            )

        if expected_action == "answer" and not relevant_ids:

            raise ValueError(
                f"Missing relevance labels: {question_id}"
            )

        if expected_action == "decline" and relevant_ids:

            raise ValueError(
                f"Unexpected relevance labels: {question_id}"
            )

        for passage_id in relevant_ids:

            if passage_id not in passage_lookup:

                raise ValueError(
                    f"Unknown passage ID: {passage_id}"
                )

            if passage_lookup[passage_id] != question["provider"]:

                raise ValueError(
                    f"Provider mismatch: {question_id}"
                )

    return True


# ==================================================
# 4. EVALUATE ONE RETRIEVAL QUESTION
# ==================================================

def run_single_evaluation(
    question_record,
    passages,
    retrieval_function,
    top_k=3
):
    """
    Execute retrieval and evaluate one question.
    """

    question = question_record["question"]

    provider = question_record["provider"]

    relevant_ids = question_record[
        "relevant_passage_ids"
    ]

    expected_action = question_record[
        "expected_action"
    ]

    # Measure retrieval execution time only.

    start_time = time.perf_counter()

    retrieved_passages = retrieval_function(
        question,
        passages,
        provider,
        top_k=top_k
    )

    end_time = time.perf_counter()

    latency_ms = (
        end_time - start_time
    ) * 1000

    # Extract retrieved passage identifiers.

    retrieved_ids = [
        passage["passage_id"]
        for passage in retrieved_passages
    ]

    # Detect cross-provider information leakage.

    cross_provider_leakage = any(
        passage["provider"] != provider
        for passage in retrieved_passages
    )

    # Calculate metrics for answerable questions.

    if expected_action == "answer":

        metrics_at_1 = evaluate_question(
            retrieved_ids,
            relevant_ids,
            k=1
        )

        metrics_at_k = evaluate_question(
            retrieved_ids,
            relevant_ids,
            k=top_k
        )

    else:

        metrics_at_1 = None

        metrics_at_k = None

    # Detect inappropriate retrieval.
    # This does not represent final answer acceptance.

    unsupported_retrieval = (
        expected_action == "decline"
        and bool(retrieved_passages)
    )

    # Record the highest retrieval score.

    highest_score = (
        retrieved_passages[0]["score"]
        if retrieved_passages
        else 0.0
    )

    return {
        "question_id": question_record["question_id"],
        "provider": provider,
        "question": question,
        "question_type": question_record["question_type"],
        "expected_action": expected_action,
        "relevant_passage_ids": relevant_ids,
        "retrieved_passage_ids": retrieved_ids,
        "retrieved_count": len(retrieved_passages),
        "highest_score": highest_score,
        "metrics_at_1": metrics_at_1,
        "metrics_at_k": metrics_at_k,
        "latency_ms": latency_ms,
        "cross_provider_leakage": cross_provider_leakage,
        "unsupported_retrieval": unsupported_retrieval
    }


# ==================================================
# 5. CALCULATE AGGREGATE PERFORMANCE
# ==================================================

def calculate_summary(results, top_k=3):
    """
    Calculate aggregate retrieval performance.
    """

    if not results:

        raise ValueError(
            "No evaluation results are available."
        )

    answerable = [
        result
        for result in results
        if result["expected_action"] == "answer"
    ]

    decline = [
        result
        for result in results
        if result["expected_action"] == "decline"
    ]

    answerable_count = len(answerable)

    decline_count = len(decline)

    total_count = len(results)

    # Calculate mean retrieval metrics.

    def mean_metric(metric_group, metric_name):

        if not answerable:

            return None

        return sum(
            result[metric_group][metric_name]
            for result in answerable
        ) / answerable_count

    # Calculate provider leakage count.

    leakage_count = sum(
        result["cross_provider_leakage"]
        for result in results
    )

    # Calculate inappropriate retrieval count.

    unsupported_count = sum(
        result["unsupported_retrieval"]
        for result in decline
    )

    unsupported_rate = (
        unsupported_count / decline_count
        if decline_count
        else None
    )

    # Calculate retrieval latency.

    latencies = [
        result["latency_ms"]
        for result in results
    ]

    return {
        "total_questions": total_count,
        "answerable_questions": answerable_count,
        "decline_questions": decline_count,
        "top_k": top_k,

        "precision_at_1": mean_metric(
            "metrics_at_1", "precision"
        ),

        f"precision_at_{top_k}": mean_metric(
            "metrics_at_k", "precision"
        ),

        "recall_at_1": mean_metric(
            "metrics_at_1", "recall"
        ),

        f"recall_at_{top_k}": mean_metric(
            "metrics_at_k", "recall"
        ),

        "hit_rate_at_1": mean_metric(
            "metrics_at_1", "hit"
        ),

        f"hit_rate_at_{top_k}": mean_metric(
            "metrics_at_k", "hit"
        ),

        f"mrr_at_{top_k}": mean_metric(
            "metrics_at_k", "reciprocal_rank"
        ),

        "average_latency_ms": (
            sum(latencies) / total_count
        ),

        "maximum_latency_ms": max(latencies),

        "cross_provider_leakage_count": leakage_count,

        "cross_provider_leakage_rate": (
            leakage_count / total_count
        ),

        "unsupported_retrieval_count": unsupported_count,

        "unsupported_retrieval_rate": unsupported_rate
    }


# ==================================================
# 6. EXECUTE COMPLETE EVALUATION
# ==================================================

def run_evaluation(
    dataset_path="tests/test_questions.json",
    retrieval_function=retrieve_by_provider,
    algorithm_name="keyword_baseline"
):
    """
    Execute the complete retrieval evaluation.
    """

    dataset = load_evaluation_dataset(
        dataset_path
    )

    passages = prepare_evaluation_passages(
        dataset
    )

    questions = dataset["questions"]

    top_k = dataset["top_k"]

    validate_ground_truth(
        questions,
        passages
    )

    results = []

    for question_record in questions:

        result = run_single_evaluation(
            question_record,
            passages,
            retrieval_function,
            top_k
        )

        results.append(result)

    summary = calculate_summary(
        results,
        top_k
    )

    return {
        "algorithm": algorithm_name,
        "dataset_name": dataset["dataset_name"],
        "dataset_version": dataset["dataset_version"],
        "corpus_type": dataset["corpus_type"],
        "total_passages": len(passages),
        "summary": summary,
        "results": results
    }


# ==================================================
# 7. DISPLAY EVALUATION SUMMARY
# ==================================================

def print_evaluation_summary(report):
    """
    Display the evaluation results in the terminal.
    """

    print("\n" + "=" * 60)

    print("EIDO RETRIEVAL PERFORMANCE EVALUATION")

    print("=" * 60)

    print("Algorithm:", report["algorithm"])

    print("Dataset:", report["dataset_name"])

    print("Dataset version:", report["dataset_version"])

    print("Corpus type:", report["corpus_type"])

    print("Total passages:", report["total_passages"])

    print("-" * 60)

    for metric, value in report["summary"].items():

        if isinstance(value, float):

            print(f"{metric}: {value:.6f}")

        else:

            print(f"{metric}: {value}")

    print("=" * 60)


# ==================================================
# 8. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    report = run_evaluation()

    print_evaluation_summary(report)