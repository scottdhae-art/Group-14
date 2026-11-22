
# ==========================================================
# EIDO AI CUSTOMER ASSISTANT
# Customer Bill Reader Module
# ==========================================================

import pytesseract
from PIL import Image
from pypdf import PdfReader
import pypdfium2 as pdfium
from io import BytesIO


# Tesseract OCR installation location
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def read_image_bill(file_data):
    """Extract text from JPG or PNG electricity bills."""

    try:
        image = Image.open(BytesIO(file_data))

        extracted_text = pytesseract.image_to_string(image)

        return extracted_text.strip()

    except Exception as error:
        return f"Image reading error: {error}"


def read_pdf_bill(file_data):
    """Extract text from normal and scanned PDF bills."""

    try:
        # First, try extracting selectable PDF text
        pdf_file = PdfReader(BytesIO(file_data))

        extracted_text = ""

        for page in pdf_file.pages:
            extracted_text += page.extract_text() or ""
            extracted_text += "\n"

        # If no text is found, use OCR on scanned pages
        if not extracted_text.strip():

            scanned_pdf = pdfium.PdfDocument(file_data)

            for page_number in range(len(scanned_pdf)):

                page = scanned_pdf[page_number]

                image = page.render(scale=2).to_pil()

                page_text = pytesseract.image_to_string(image)

                extracted_text += page_text + "\n"

        return extracted_text.strip()

    except Exception as error:
        return f"PDF reading error: {error}"


def read_uploaded_bill(uploaded_file):
    """Read an uploaded PDF, JPG or PNG bill."""

    file_name = uploaded_file.name.lower()

    file_data = uploaded_file.getvalue()

    if file_name.endswith((".jpg", ".jpeg", ".png")):

        return read_image_bill(file_data)

    elif file_name.endswith(".pdf"):

        return read_pdf_bill(file_data)

    else:

        return "Unsupported bill file format."

