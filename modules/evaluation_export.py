import csv
import json

from pathlib import Path
from datetime import datetime, timezone

from modules.evaluation_runner import run_evaluation


# ==================================================
# 1. PREPARE OUTPUT DIRECTORY
# ==================================================

def prepare_output_directory(
    output_directory="tests/results"
):
    """
    Create the evaluation output directory
    if it does not already exist.
    """

    output_directory = Path(output_directory)

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return output_directory


# ==================================================
# 2. EXPORT INDIVIDUAL QUESTION RESULTS
# ==================================================

def export_question_results(
    report,
    output_path,
    evaluation_timestamp
):
    """
    Export individual retrieval evaluation
    results to a CSV file.
    """

    output_path = Path(output_path)

    top_k = report["summary"]["top_k"]

    fieldnames = [
        "evaluation_timestamp",
        "algorithm",
        "dataset_version",
        "corpus_type",
        "question_id",
        "provider",
        "question",
        "question_type",
        "expected_action",
        "relevant_passage_ids",
        "retrieved_passage_ids",
        "retrieved_count",
        "highest_score",
        "precision_at_1",
        f"precision_at_{top_k}",
        "recall_at_1",
        f"recall_at_{top_k}",
        "hit_at_1",
        f"hit_at_{top_k}",
        f"reciprocal_rank_at_{top_k}",
        "latency_ms",
        "cross_provider_leakage",
        "unsupported_retrieval"
    ]

    # Prevent duplicate column names when K = 1.

    fieldnames = list(dict.fromkeys(fieldnames))

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for result in report["results"]:

            metrics_at_1 = (
                result["metrics_at_1"] or {}
            )

            metrics_at_k = (
                result["metrics_at_k"] or {}
            )

            row = {
                "evaluation_timestamp":
                    evaluation_timestamp,

                "algorithm":
                    report["algorithm"],

                "dataset_version":
                    report["dataset_version"],

                "corpus_type":
                    report["corpus_type"],

                "question_id":
                    result["question_id"],

                "provider":
                    result["provider"],

                "question":
                    result["question"],

                "question_type":
                    result["question_type"],

                "expected_action":
                    result["expected_action"],

                "relevant_passage_ids":
                    json.dumps(
                        result["relevant_passage_ids"]
                    ),

                "retrieved_passage_ids":
                    json.dumps(
                        result["retrieved_passage_ids"]
                    ),

                "retrieved_count":
                    result["retrieved_count"],

                "highest_score":
                    result["highest_score"],

                "precision_at_1":
                    metrics_at_1.get("precision", ""),

                f"precision_at_{top_k}":
                    metrics_at_k.get("precision", ""),

                "recall_at_1":
                    metrics_at_1.get("recall", ""),

                f"recall_at_{top_k}":
                    metrics_at_k.get("recall", ""),

                "hit_at_1":
                    metrics_at_1.get("hit", ""),

                f"hit_at_{top_k}":
                    metrics_at_k.get("hit", ""),

                f"reciprocal_rank_at_{top_k}":
                    metrics_at_k.get(
                        "reciprocal_rank", ""
                    ),

                "latency_ms":
                    result["latency_ms"],

                "cross_provider_leakage":
                    result["cross_provider_leakage"],

                "unsupported_retrieval":
                    result["unsupported_retrieval"]
            }

            writer.writerow(row)

    return output_path


# ==================================================
# 3. EXPORT AGGREGATE PERFORMANCE SUMMARY
# ==================================================

def export_summary(
    report,
    output_path,
    evaluation_timestamp
):
    """
    Export aggregate evaluation metrics
    to a CSV file.
    """

    output_path = Path(output_path)

    summary_row = {
        "evaluation_timestamp":
            evaluation_timestamp,

        "algorithm":
            report["algorithm"],

        "dataset_name":
            report["dataset_name"],

        "dataset_version":
            report["dataset_version"],

        "corpus_type":
            report["corpus_type"],

        "total_passages":
            report["total_passages"]
    }

    summary_row.update(
        report["summary"]
    )

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(summary_row.keys())
        )

        writer.writeheader()

        writer.writerow(summary_row)

    return output_path


# ==================================================
# 4. EXPORT COMPLETE EVALUATION REPORT
# ==================================================

def export_evaluation_report(
    report,
    output_directory="tests/results",
    overwrite=False
):
    """
    Export individual question results and
    aggregate evaluation performance.
    """

    output_directory = prepare_output_directory(
        output_directory
    )

    algorithm_name = report["algorithm"]

    # Prevent invalid or unsafe filenames.

    if (
        not isinstance(algorithm_name, str)
        or not algorithm_name
        or not all(
            character.isascii()
            and (
                character.isalnum()
                or character in "_-"
            )
            for character in algorithm_name
        )
    ):

        raise ValueError(
            "Invalid algorithm name."
        )

    evaluation_timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    results_path = output_directory / (
        f"{algorithm_name}_results.csv"
    )

    summary_path = output_directory / (
        f"{algorithm_name}_summary.csv"
    )

    # Protect previously recorded experiments.

    if not overwrite:

        if results_path.exists() or summary_path.exists():

            raise FileExistsError(
                "Evaluation files already exist. "
                "Use overwrite=True to replace them."
            )

    export_question_results(
        report,
        results_path,
        evaluation_timestamp
    )

    export_summary(
        report,
        summary_path,
        evaluation_timestamp
    )

    return {
        "results_path": results_path,
        "summary_path": summary_path
    }


# ==================================================
# 5. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    report = run_evaluation()

    exported_files = export_evaluation_report(
        report
    )

    print("\nEIDO EVALUATION EXPORT")

    print("=" * 60)

    print(
        "Algorithm:",
        report["algorithm"]
    )

    print(
        "Questions exported:",
        len(report["results"])
    )

    print(
        "Results file:",
        exported_files["results_path"]
    )

    print(
        "Summary file:",
        exported_files["summary_path"]
    )

    print("\nExport completed successfully.")