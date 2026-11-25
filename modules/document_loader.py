from pathlib import Path
from urllib.parse import urlparse
import pymupdf
import json

def load_single_document(file_path):
    """
    Load a single TXT or PDF document.

    Preserve provider, filename and page information.
    """

    documents = []

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    provider = file_path.parent.name.upper()

    extension = file_path.suffix.lower()

    # Load TXT document

    if extension == ".txt":

        text = file_path.read_text(encoding="utf-8")

        if text.strip():

            documents.append({
                "provider": provider,
                "filename": file_path.name,
                "page": 1,
                "text": text
            })

    # Load PDF document

    elif extension == ".pdf":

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

    else:

        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    return documents
# ==================================================
# 1. DOCUMENT LOADING
# ==================================================

def load_documents(folder_path):
    """
    Load supported TXT and PDF documents from a provider folder
    using the single-document extraction function.
    """

    documents = []
    folder = Path(folder_path)

    if not folder.is_dir():
        return documents

    valid_extensions = {".txt", ".pdf"}

    for file_path in sorted(folder.iterdir()):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in valid_extensions:
            continue

        extracted_documents = load_single_document(file_path)

        documents.extend(extracted_documents)

    return documents

# ==================================================
# 2. PASSAGE SPLITTING AND METADATA PRESERVATION
# ==================================================

def split_into_passages(documents, chunk_size=100, overlap=20):
    """
    Split loaded documents into smaller searchable passages.
    Preserve provider and source information.
    """

    if chunk_size <= 0:
        raise ValueError(
            "chunk_size must be greater than zero."
        )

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


# ==================================================
# 3. DOCUMENT REGISTRY VALIDATION
# ==================================================

def validate_registry(
    registry,
    base_folder="data/knowledge_base"
):
    """
    Validate the registry structure, document metadata,
    provider information, approval status and source.
    """

    valid_providers = {
        "JPS",
        "NWC",
        "FLOW",
        "DIGICEL"
    }

    valid_statuses = {
        "approved",
        "pending_review",
        "rejected",
        "test_only"
    }

    valid_extensions = {
        ".txt",
        ".pdf"
    }

    valid_source_types = {
        "official_public_document",
        "fictional_test",
        "fictional_demo"
    }

    required_fields = {
        "document_id",
        "provider",
        "filename",
        "title",
        "category",
        "source_type",
        "source_url",
        "approval_status",
        "version"
    }

    seen_ids = set()
    seen_files = set()

    # Validate the registry structure

    if not isinstance(registry, dict):
        raise ValueError(
            "Registry must be a dictionary."
        )

    if "documents" not in registry:
        raise ValueError(
            "Registry is missing the documents list."
        )

    if not isinstance(registry["documents"], list):
        raise ValueError(
            "Documents must be stored in a list."
        )

    # Validate each registered document

    for record in registry["documents"]:

        if not isinstance(record, dict):
            raise ValueError(
                "Each document record must be a dictionary."
            )

        # Check for missing required metadata

        missing_fields = required_fields - set(record.keys())

        if missing_fields:
            raise ValueError(
                f"Missing required fields: {missing_fields}"
            )

        # Check for invalid or empty metadata

        for field in required_fields - {"source_url"}:

            if (
                not isinstance(record[field], str)
                or not record[field].strip()
            ):
                raise ValueError(
                    f"Invalid or empty field: {field}"
                )

        # Extract document metadata

        document_id = record["document_id"]
        provider = record["provider"]
        filename = record["filename"]
        status = record["approval_status"]
        source_type = record["source_type"]
        source_url = record["source_url"]

        # Validate provider

        if provider not in valid_providers:
            raise ValueError(
                f"Invalid provider: {provider}"
            )

        # Validate approval status

        if status not in valid_statuses:
            raise ValueError(
                f"Invalid approval status: {status}"
            )

        # Validate filename

        if "/" in filename or "\\" in filename or ":" in filename:
            raise ValueError(
                f"Invalid document filename: {filename}"
            )

        # Validate supported file extension

        extension = Path(filename).suffix.lower()

        if extension not in valid_extensions:
            raise ValueError(
                f"Unsupported file format: {filename}"
            )

        # Construct the expected document path

        document_path = (
            Path(base_folder)
            / provider.lower()
            / filename
        )

        # Check whether eligible documents exist

        if status in {"approved", "test_only"}:

            if not document_path.is_file():
                raise FileNotFoundError(
                    f"Registered document not found: {document_path}"
                )

        # Validate source type

        if source_type not in valid_source_types:
            raise ValueError(
                f"Invalid source type: {source_type}"
            )

        # Validate official document source URL

        if source_type == "official_public_document":

            if not isinstance(source_url, str):
                raise ValueError(
                    f"Missing source URL: {document_id}"
                )

            parsed_url = urlparse(source_url)

            if (
                parsed_url.scheme not in {"http", "https"}
                or not parsed_url.hostname
            ):
                raise ValueError(
                    f"Invalid source URL: {document_id}"
                )

        # Prevent fictional test documents from
        # becoming approved production documents

        if source_type == "fictional_test":

            if status == "approved":
                raise ValueError(
                    f"Test document cannot be approved: {document_id}"
                )

        # Detect duplicate document IDs

        if document_id in seen_ids:
            raise ValueError(
                f"Duplicate document ID: {document_id}"
            )

        # Detect duplicate file registrations

        file_key = (provider, filename.lower())

        if file_key in seen_files:
            raise ValueError(
                f"Duplicate file registration: {filename}"
            )

        seen_ids.add(document_id)
        seen_files.add(file_key)

    return True


# ==================================================
# 4. APPROVED DOCUMENT LOADING
# ==================================================

def load_approved_documents(
    registry_path="data/document_registry.json",
    base_folder="data/knowledge_base",
    test_mode=False
):
    """
    Load only eligible registered documents.

    Production mode:
        Only approved documents are loaded.

    Test mode:
        Approved and test_only documents are loaded.
    """

    registry_file = Path(registry_path)

    if not registry_file.is_file():
        raise FileNotFoundError(
            f"Document registry not found: {registry_path}"
        )

    # Load the document registry

    with registry_file.open("r", encoding="utf-8") as file:
        registry = json.load(file)

    # Validate the registry

    validate_registry(registry, base_folder)

    approved_documents = []

    # Process each registered document

    for record in registry["documents"]:

        status = record["approval_status"]

        # Determine document eligibility

        if status == "approved":
            pass

        elif status == "test_only" and test_mode:
            pass

        else:
            continue

        # Construct the exact registered document path

        document_path = (
            Path(base_folder)
            / record["provider"].lower()
            / record["filename"]
        )

        # Extract only the registered document

        documents = load_single_document(document_path)

        # Attach registered metadata

        for document in documents:

            document["document_id"] = record["document_id"]
            document["title"] = record["title"]
            document["category"] = record["category"]
            document["source_type"] = record["source_type"]
            document["source_url"] = record["source_url"]
            document["approval_status"] = status
            document["version"] = record["version"]

            approved_documents.append(document)

    return approved_documents
