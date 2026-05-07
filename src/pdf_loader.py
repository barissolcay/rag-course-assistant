from __future__ import annotations

from pathlib import Path

import fitz

from . import config
from .ocr import ocr_pdf_page
from .text_cleaner import clean_text


def load_pdf(path: Path, course: str) -> list[dict]:
    records: list[dict] = []
    with fitz.open(path) as document:
        for index, page in enumerate(document, start=1):
            native_text = clean_text(page.get_text("text"))
            extraction_method = "native"
            error = ""
            text = native_text

            if len(native_text) < config.MIN_TEXT_LENGTH_FOR_NATIVE_EXTRACTION:
                ocr_result = ocr_pdf_page(page)
                if ocr_result.text:
                    text = ocr_result.text
                extraction_method = ocr_result.method
                error = ocr_result.error

            records.append(
                {
                    "course": course,
                    "file_name": path.name,
                    "file_path": str(path),
                    "source_type": "pdf",
                    "page": index,
                    "slide": -1,
                    "section": "",
                    "text": text,
                    "native_char_count": len(native_text),
                    "char_count": len(text),
                    "extraction_method": extraction_method,
                    "error": error,
                }
            )
    return records


def inspect_pdf(path: Path, course: str) -> dict:
    try:
        with fitz.open(path) as document:
            page_count = len(document)
            native_lengths = [len(clean_text(page.get_text("text"))) for page in document]
    except Exception as exc:
        return {
            "course": course,
            "file_name": path.name,
            "file_type": "pdf",
            "unit_count": 0,
            "native_read_units": 0,
            "ocr_required_units": 0,
            "low_text_units": 0,
            "total_chars": 0,
            "avg_chars_per_unit": 0,
            "status": "unsupported_or_error",
            "error": str(exc),
        }

    low_text_units = sum(length < config.MIN_TEXT_LENGTH_FOR_NATIVE_EXTRACTION for length in native_lengths)
    empty_units = sum(length == 0 for length in native_lengths)
    total_chars = sum(native_lengths)
    if page_count == 0:
        status = "unsupported_or_error"
    elif low_text_units == 0:
        status = "usable_native"
    elif low_text_units >= max(1, page_count // 2):
        status = "poor_quality" if empty_units >= max(1, page_count // 3) else "needs_ocr"
    else:
        status = "needs_ocr"

    return {
        "course": course,
        "file_name": path.name,
        "file_type": "pdf",
        "unit_count": page_count,
        "native_read_units": page_count - low_text_units,
        "ocr_required_units": low_text_units,
        "low_text_units": low_text_units,
        "total_chars": total_chars,
        "avg_chars_per_unit": round(total_chars / page_count, 1) if page_count else 0,
        "status": status,
        "error": "",
    }
