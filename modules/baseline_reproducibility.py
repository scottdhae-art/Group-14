import csv
import math
import tempfile

from pathlib import Path

from modules.evaluation_runner import run_evaluation
from modules.evaluation_export import export_evaluation_report
from modules.baseline_integrity import verify_baseline_integrity


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RESULTS_DIRECTORY = PROJECT_ROOT / "tests" / "results"

BASELINE_RESULTS = (
    RESULTS_DIRECTORY / "keyword_baseline_results.csv"
)

BASELINE_SUMMARY = (
    RESULTS_DIRECTORY / "keyword_baseline_summary.csv"
)

IGNORED_FIELDS = {
    "evaluation_timestamp",
    "latency_ms",
    "average_latency_ms",
    "maximum_latency_ms"
}


# ==================================================
# 2. LOAD CSV RECORDS
# ==================================================

def load_csv_records(file_path):
    """
    Load CSV records and column names.
    """

    file_path = Path(file_path)

    if not file_path.is_file():

        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        return reader.fieldnames, list(reader)


# ==================================================
# 3. COMPARE INDIVIDUAL VALUES
# ==================================================

def compare_values(original, current):
    """
    Compare text exactly and numerical values
    using floating-point tolerance.
    """

    if original == current:

        return True

    try:

        return math.isclose(
            float(original),
            float(current),
            rel_tol=1e-9,
            abs_tol=1e-9
        )

    except (ValueError, TypeError):

        return False


# ==================================================
# 4. COMPARE CSV FILES
# ==================================================

def compare_csv_files(original_path, current_path):
    """
    Compare deterministic CSV fields while
    excluding execution-dependent measurements.
    """

    original_fields, original_rows = load_csv_records(
        original_path
    )

    current_fields, current_rows = load_csv_records(
        current_path
    )

    differences = []

    compared_values = 0

    if original_fields != current_fields:

        differences.append(
            "CSV column structure differs."
        )

    if len(original_rows) != len(current_rows):

        differences.append(
            f"Row count differs: "
            f"{len(original_rows)} vs "
            f"{len(current_rows)}"
        )

    if differences:

        return {
            "rows": len(original_rows),
            "compared_values": compared_values,
            "differences": differences,
            "passed": False
        }

    for row_number, (original, current) in enumerate(
        zip(original_rows, current_rows),
        start=1
    ):

        for field in original_fields:

            if field in IGNORED_FIELDS:

                continue

            compared_values += 1

            if not compare_values(
                original[field],
                current[field]
            ):

                differences.append({
                    "row": row_number,
                    "field": field,
                    "original": original[field],
                    "current": current[field]
                })

    return {
        "rows": len(original_rows),
        "compared_values": compared_values,
        "differences": differences,
        "passed": not differences
    }


# ==================================================
# 5. VERIFY EXPERIMENTAL REPRODUCIBILITY
# ==================================================

def verify_reproducibility():
    """
    Execute a fresh keyword baseline experiment
    without overwriting the original results.
    """

    initial_integrity = verify_baseline_integrity()

    if not initial_integrity["integrity_passed"]:

        raise RuntimeError(
            "Original baseline integrity check failed."
        )

    fresh_report = run_evaluation()

    with tempfile.TemporaryDirectory() as folder:

        fresh_files = export_evaluation_report(
            fresh_report,
            output_directory=Path(folder)
        )

        results_comparison = compare_csv_files(
            BASELINE_RESULTS,
            fresh_files["results_path"]
        )

        summary_comparison = compare_csv_files(
            BASELINE_SUMMARY,
            fresh_files["summary_path"]
        )

    final_integrity = verify_baseline_integrity()

    reproducibility_passed = (
        results_comparison["passed"]
        and summary_comparison["passed"]
        and final_integrity["integrity_passed"]
    )

    return {
        "results_comparison": results_comparison,
        "summary_comparison": summary_comparison,
        "original_files_preserved": (
            final_integrity["integrity_passed"]
        ),
        "reproducibility_passed": (
            reproducibility_passed
        )
    }


# ==================================================
# 6. DISPLAY VERIFICATION REPORT
# ==================================================

def print_reproducibility_report(report):

    print("\nEIDO BASELINE REPRODUCIBILITY REPORT")

    print("=" * 60)

    results = report["results_comparison"]

    summary = report["summary_comparison"]

    print("Individual question results")

    print("Rows compared:", results["rows"])

    print(
        "Values compared:",
        results["compared_values"]
    )

    print(
        "Differences:",
        len(results["differences"])
    )

    print("-" * 60)

    print("Experimental summary")

    print("Rows compared:", summary["rows"])

    print(
        "Values compared:",
        summary["compared_values"]
    )

    print(
        "Differences:",
        len(summary["differences"])
    )

    print("-" * 60)

    for difference in results["differences"]:

        print("[RESULT DIFFERENCE]", difference)

    for difference in summary["differences"]:

        print("[SUMMARY DIFFERENCE]", difference)

    print(
        "Original files preserved:",
        report["original_files_preserved"]
    )

    print("-" * 60)

    if report["reproducibility_passed"]:

        print("Reproducibility verification: PASSED")

    else:

        print("Reproducibility verification: FAILED")


# ==================================================
# 7. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    report = verify_reproducibility()

    print_reproducibility_report(report)

    if not report["reproducibility_passed"]:

        raise SystemExit(1)