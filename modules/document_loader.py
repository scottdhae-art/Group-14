
from pathlib import Path
import pymupdf
import json

def load_documents(folder_path):
    """
    Load TXT and PDF documents from a provider folder.
    Preserve provider, filename and page information.
    """

    documents = []
    folder = Path(folder_path)

    if not folder.exists():
        return documents

    provider = folder.name.upper()

    for file_path in sorted(folder.iterdir()):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() == ".txt":

            text = file_path.read_text(encoding="utf-8")

            if text.strip():
                documents.append({
                    "provider": provider,
                    "filename": file_path.name,
                    "page": 1,
                    "text": text
                })

        elif file_path.suffix.lower() == ".pdf":

            with pymupdf.open(file_path) as pdf:

                for page_number, page in enumerate(pdf, start=1):

                    text = page.get_text(sort=True)

                    if text.strip():
                        documents.append({
                            "provider": provider,
                            "filename": file_path.name,
                            "page": page_number,
                            "text": text
                        })

    return documents

def split_into_passages(documents, chunk_size=100, overlap=20):
    """
    Split loaded documents into smaller searchable passages.
    Preserve provider and source information.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be zero or smaller than chunk_size."
        )

    passages = []

    for document in documents:

        words = document["text"].split()

        step = chunk_size - overlap

        for start in range(0, len(words), step):

            chunk = words[start:start + chunk_size]

            if not chunk:
                continue

            passage = {
                "passage_id": (
                f"{document['provider']}-"
                f"{document['filename']}-"
                f"P{document.get('page', 1)}-"
                f"W{start}"
            ),
            "document_id": document.get("document_id"),
            "provider": document["provider"],
            "filename": document["filename"],
            "title": document.get("title"),
            "category": document.get("category"),
            "source_type": document.get("source_type"),
            "source_url": document.get("source_url"),
            "approval_status": document.get("approval_status"),
            "version": document.get("version"),
            "page": document.get("page", 1),
            "text": " ".join(chunk)

    }

            passages.append(passage)

            if start + chunk_size >= len(words):
                break

    return passages

def load_approved_documents(
    registry_path="data/document_registry.json",
    base_folder="data/knowledge_base",
    test_mode=False
):
    """
    Load documents using the approval registry.

    Production mode:
        Only approved documents are loaded.

    Test mode:
        Approved and test_only documents are loaded.
    """

    registry_file = Path(registry_path)

    if not registry_file.exists():
        raise FileNotFoundError(
            f"Document registry not found: {registry_path}"
        )

    with registry_file.open("r", encoding="utf-8") as file:
        registry = json.load(file)

    approved_documents = []

    for record in registry["documents"]:

        status = record["approval_status"]

        if status == "approved":
            pass

        elif status == "test_only" and test_mode:
            pass

        else:
            continue

        provider = record["provider"].lower()

        provider_folder = Path(base_folder) / provider

        documents = load_documents(provider_folder)

        for document in documents:

            if document["filename"] != record["filename"]:
                continue

            document["document_id"] = record["document_id"]
            document["title"] = record["title"]
            document["category"] = record["category"]
            document["source_type"] = record["source_type"]
            document["source_url"] = record["source_url"]
            document["approval_status"] = status
            document["version"] = record["version"]

            approved_documents.append(document)

    return approved_documents