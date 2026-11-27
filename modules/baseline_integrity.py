import hashlib
import json
import platform

from pathlib import Path
from datetime import datetime, timezone


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MANIFEST_PATH = (
    PROJECT_ROOT
    / "tests"
    / "results"
    / "keyword_baseline_manifest.json"
)

BASELINE_FILES = [
    "tests/results/keyword_baseline_results.csv",
    "tests/results/keyword_baseline_summary.csv",
    "tests/test_questions.json",
    "data/document_registry.json",
    "data/knowledge_base/jps/sample_jps_energy.txt",
    "data/knowledge_base/nwc/sample_nwc_water.txt",
    "data/knowledge_base/flow/sample_flow_service.txt",
    "data/knowledge_base/digicel/sample_digicel_service.txt",
    "modules/document_loader.py",
    "modules/retrieval.py",
    "modules/evaluation.py",
    "modules/evaluation_runner.py",
    "modules/evaluation_export.py",
    "requirements.txt"
]


# ==================================================
# 2. CALCULATE FILE CHECKSUM
# ==================================================

def calculate_sha256(file_path):
    """
    Calculate the SHA-256 checksum of a file.
    """

    file_path = Path(file_path)

    if not file_path.is_file():

        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    sha256_hash = hashlib.sha256()

    with file_path.open("rb") as file:

        for block in iter(
            lambda: file.read(65536),
            b""
        ):

            sha256_hash.update(block)

    return sha256_hash.hexdigest()


# ==================================================
# 3. CREATE BASELINE MANIFEST
# ==================================================

def create_baseline_manifest(overwrite=False):
    """
    Record checksums and metadata for the
    original keyword baseline experiment.
    """

    if MANIFEST_PATH.exists() and not overwrite:

        raise FileExistsError(
            "Baseline manifest already exists."
        )

    file_records = []

    for relative_path in BASELINE_FILES:

        file_path = PROJECT_ROOT / relative_path

        checksum = calculate_sha256(file_path)

        file_records.append({
            "path": relative_path,
            "size_bytes": file_path.stat().st_size,
            "sha256": checksum
        })

    manifest = {
        "project": "EIDO",
        "algorithm": "keyword_baseline",
        "manifest_version": "1.0",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "hash_algorithm": "SHA-256",
        "python_version": platform.python_version(),
        "operating_system": platform.system(),
        "total_files": len(file_records),
        "files": file_records
    }

    MANIFEST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with MANIFEST_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            manifest,
            file,
            indent=4
        )

    return manifest


# ==================================================
# 4. VERIFY BASELINE INTEGRITY
# ==================================================

def verify_baseline_integrity():
    """
    Compare current files against the
    original baseline checksums.
    """

    if not MANIFEST_PATH.is_file():

        raise FileNotFoundError(
            "Baseline manifest does not exist."
        )

    with MANIFEST_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        manifest = json.load(file)

    verified = []
    modified = []
    missing = []

    for record in manifest["files"]:

        relative_path = record["path"]

        file_path = PROJECT_ROOT / relative_path

        if not file_path.is_file():

            missing.append(relative_path)

            continue

        current_checksum = calculate_sha256(
            file_path
        )

        if current_checksum == record["sha256"]:

            verified.append(relative_path)

        else:

            modified.append(relative_path)

    return {
        "total_files": len(manifest["files"]),
        "verified": verified,
        "modified": modified,
        "missing": missing,
        "integrity_passed": (
            not modified and not missing
        )
    }


# ==================================================
# 5. DISPLAY VERIFICATION RESULTS
# ==================================================

def print_integrity_report(report):

    print("\nEIDO BASELINE INTEGRITY REPORT")

    print("=" * 60)

    print(
        "Total files:",
        report["total_files"]
    )

    print(
        "Verified files:",
        len(report["verified"])
    )

    print(
        "Modified files:",
        len(report["modified"])
    )

    print(
        "Missing files:",
        len(report["missing"])
    )

    print("-" * 60)

    for file_path in report["verified"]:

        print("[VERIFIED]", file_path)

    for file_path in report["modified"]:

        print("[MODIFIED]", file_path)

    for file_path in report["missing"]:

        print("[MISSING]", file_path)

    print("-" * 60)

    if report["integrity_passed"]:

        print("Integrity verification: PASSED")

    else:

        print("Integrity verification: FAILED")


# ==================================================
# 6. MAIN EXECUTION
# ==================================================

if __name__ == "__main__":

    if not MANIFEST_PATH.exists():

        manifest = create_baseline_manifest()

        print("Baseline manifest created.")

        print(
            "Files recorded:",
            manifest["total_files"]
        )

        print(
            "Manifest location:",
            MANIFEST_PATH
        )

    report = verify_baseline_integrity()

    print_integrity_report(report)

    if not report["integrity_passed"]:

        raise SystemExit(1)