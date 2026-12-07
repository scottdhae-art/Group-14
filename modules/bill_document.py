"""Bounded, in-memory text extraction for uploaded bills."""

from dataclasses import dataclass, field
from pathlib import PurePath

import pymupdf

from config import MAX_BILL_PDF_PAGES, MAX_BILL_TEXT_LENGTH, MAX_BILL_UPLOAD_MB


class BillError(ValueError):
    """Safe feedback suitable for showing to the uploader."""


@dataclass(frozen=True)
class BillLine:
    page: int | None
    number: int
    text: str = field(repr=False)

    @property
    def location(self):
        if self.page is None:
            return f"TXT line {self.number}"
        return f"PDF page {self.page}, line {self.number}"


def _text_parts(data, suffix):
    if suffix == ".txt":
        if data.startswith((b"%PDF-", b"\xef\xbb\xbf%PDF-")):
            raise BillError("The file contains PDF data. Upload it with a .pdf extension.")
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise BillError("Save the TXT bill as UTF-8 and try again.") from None
        if any(not char.isprintable() and char not in "\r\n\t\u00a0" for char in text):
            raise BillError("The TXT file contains unsupported control characters or binary data.")
        yield None, text
        return

    if not data.startswith(b"%PDF-"):
        raise BillError("The file does not have a valid PDF header.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            if document.needs_pass:
                raise BillError("This PDF is password-protected. Use an unlocked copy.")
            if document.is_repaired:
                raise BillError("This PDF appears damaged. Export a fresh copy.")
            if document.page_count > MAX_BILL_PDF_PAGES:
                raise BillError(f"Use a PDF with at most {MAX_BILL_PDF_PAGES} pages.")
            for number, page in enumerate(document, start=1):
                yield number, page.get_text(sort=True)
    except BillError:
        raise
    except (pymupdf.FileDataError, RuntimeError, ValueError, OSError):
        raise BillError("This PDF could not be read. Export a fresh copy.") from None


def extract_bill_lines(filename, data):
    """Return readable lines with their original page and line positions."""
    suffix = PurePath(filename).suffix.lower()
    if suffix not in {".pdf", ".txt"}:
        raise BillError("Upload a PDF or UTF-8 TXT bill.")
    if not data:
        raise BillError("The file is empty.")
    if len(data) > MAX_BILL_UPLOAD_MB * 1024 * 1024:
        raise BillError(f"Use a file no larger than {MAX_BILL_UPLOAD_MB} MB.")

    lines = []
    length = 0
    for page, text in _text_parts(data, suffix):
        length += len(text)
        if length > MAX_BILL_TEXT_LENGTH:
            raise BillError("This document contains too much text. Upload the relevant pages.")
        for number, line in enumerate(text.splitlines(), start=1):
            cleaned = " ".join(line.split())
            if cleaned:
                lines.append(BillLine(page, number, cleaned))
    if not lines and suffix == ".pdf":
        raise BillError("This PDF has no readable text. Use a text PDF or UTF-8 TXT export.")
    if not lines:
        raise BillError("The TXT file has no readable text.")
    return tuple(lines)
