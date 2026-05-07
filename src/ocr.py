from __future__ import annotations

import shutil
from dataclasses import dataclass

import fitz

from . import config
from .text_cleaner import clean_text


@dataclass(frozen=True)
class OCRResult:
    text: str
    method: str
    error: str = ""


def is_tesseract_available() -> bool:
    return shutil.which("tesseract") is not None


def ocr_pdf_page(page: fitz.Page, languages: str | None = None) -> OCRResult:
    if not config.ENABLE_OCR_FALLBACK:
        return OCRResult("", "ocr_disabled", "OCR fallback is disabled")
    if not is_tesseract_available():
        return OCRResult("", "ocr_unavailable", "Tesseract executable was not found on PATH")

    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        return OCRResult("", "ocr_unavailable", f"OCR Python dependency is missing: {exc}")

    try:
        matrix = fitz.Matrix(config.OCR_ZOOM, config.OCR_ZOOM)
        pixmap = page.get_pixmap(matrix=matrix, alpha=False)
        image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
        raw_text = pytesseract.image_to_string(image, lang=languages or config.OCR_LANGUAGES)
        text = clean_text(raw_text)
        return OCRResult(text, "ocr" if text else "ocr_failed", "" if text else "OCR returned empty text")
    except Exception as exc:
        return OCRResult("", "ocr_failed", str(exc))
