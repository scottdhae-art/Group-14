"""Load reviewed public sources independently from the experimental corpus."""

import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlparse

from pymupdf import FileDataError

from config import GENERAL_SCOPE
from modules.document_loader import load_single_document, split_into_passages
from modules.response_handler import SENTENCE_BOUNDARY
from modules.retrieval import VALID_PROVIDERS
from modules.tfidf import content_terms


PRODUCTION_SCOPES = VALID_PROVIDERS | {GENERAL_SCOPE}


def prepare_production_passages(documents, metadata):
    """Keep prepared summaries searchable as self-contained statements."""
    if metadata.get("content_kind") == "prepared_summary":
        for document in documents:
            offset = 0
            for paragraph in re.split(r"\n[ \t]*\n", document["text"]):
                text = " ".join(paragraph.split())
                passages = []
                for sentence in SENTENCE_BOUNDARY.split(text):
                    if not content_terms(sentence):
                        continue
                    offset += 1
                    [passage] = split_into_passages(
                        [{**document, "text": sentence}], chunk_size=max(100, len(sentence.split())),
                    )
                    passages.append({**passage, **metadata, "passage_id": f"{passage['passage_id']}-S{offset}"})
                for index, passage in enumerate(passages):
                    yield {**passage, "previous_sentence": passages[index - 1] if index else None,
                           "next_sentence": passages[index + 1] if index + 1 < len(passages) else None}
        return
    for passage in split_into_passages(documents):
        if content_terms(passage["text"]):
            yield {**passage, **metadata}


def _approved_public(record):
    return (
        isinstance(record, dict)
        and record.get("source_type") == "official_public_document"
        and record.get("review_status") == "reviewed"
        and record.get("approval_status") == "approved"
    )


def _load_record(record, provider, root):
    fields = ("document_id", "title", "category", "filename", "source_origin", "version")
    if any(not isinstance(record.get(key), str) or not record[key].strip() for key in fields):
        raise ValueError("Missing approved-source metadata.")

    url = record.get("source_url")
    if url is not None:
        parsed = urlparse(url) if isinstance(url, str) else None
        if not parsed or parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None:
            raise ValueError("Invalid public source URL.")
    kind = record.get("content_kind")
    section = record.get("source_section")
    if kind not in (None, "original", "prepared_summary"):
        raise ValueError("Invalid source content kind.")
    if section is not None and (not isinstance(section, str) or not section.strip()):
        raise ValueError("Invalid source section.")
    if kind == "prepared_summary" and not (url and section):
        raise ValueError("A prepared summary needs a public URL and source section.")

    name = record["filename"]
    if any(character in name for character in "/\\:") or Path(name).suffix.lower() not in {".pdf", ".txt"}:
        raise ValueError("Invalid public source filename.")
    folder = root / provider.lower()
    path = folder / name
    if folder.resolve() != folder or path.resolve() != path:
        raise ValueError("Approved source is outside its provider folder.")
    checksum = record.get("sha256")
    if checksum is not None and (
        not isinstance(checksum, str) or not re.fullmatch(r"[a-f0-9]{64}", checksum)
        or sha256(path.read_bytes()).hexdigest() != checksum
    ):
        raise ValueError("Approved source checksum does not match.")
    extracted = load_single_document(path)
    if not extracted:
        raise ValueError("Approved source has no readable text.")

    fingerprint = sha256(" ".join(" ".join(page["text"].split()).casefold() for page in extracted).encode("utf-8"))
    metadata = {
        key: record[key] for key in ("source_origin", "review_status", "content_kind", "source_section")
        if record.get(key) is not None
    }
    documents = [{**record, **page, "provider": provider} for page in extracted]
    return fingerprint.digest(), list(prepare_production_passages(documents, metadata))


def load_production_passages(registry_path, base_folder):
    """Return passages and the providers with unreadable or invalid approved sources."""
    with Path(registry_path).open(encoding="utf-8") as file:
        registry = json.load(file)
    if not isinstance(registry, dict) or not isinstance(registry.get("documents"), list):
        raise ValueError("Invalid production registry.")

    eligible = [record for record in registry["documents"] if _approved_public(record)]
    identifiers = Counter(
        record["document_id"] for record in eligible if isinstance(record.get("document_id"), str)
    )
    filenames = Counter(
        (record.get("provider", "").upper(), record["filename"].lower())
        for record in eligible
        if isinstance(record.get("provider"), str) and isinstance(record.get("filename"), str)
    )
    root = Path(base_folder).resolve()
    passages = []
    failed_providers = set()
    seen = set()
    for record in eligible:
        provider = record.get("provider")
        if not isinstance(provider, str) or provider.upper() not in PRODUCTION_SCOPES:
            continue
        provider = provider.upper()
        try:
            identifier, filename = record.get("document_id"), record.get("filename")
            if isinstance(identifier, str) and identifiers[identifier] > 1:
                raise ValueError("Duplicate approved document ID.")
            if isinstance(filename, str) and filenames[(provider, filename.lower())] > 1:
                raise ValueError("Duplicate approved document filename.")
            fingerprint, chunks = _load_record(record, provider, root)
            if not chunks or (provider, fingerprint) in seen:
                raise ValueError("Empty or duplicate approved document content.")
            seen.add((provider, fingerprint))
            passages.extend(chunks)
        except (OSError, ValueError, RuntimeError, FileDataError):
            failed_providers.add(provider)
    return passages, failed_providers
