from __future__ import annotations

from pathlib import Path

from .text_cleaner import clean_text


def _load_presentation(path: Path):
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise RuntimeError("python-pptx is required to read PPTX files") from exc
    return Presentation(path)


def load_pptx(path: Path, course: str) -> list[dict]:
    presentation = _load_presentation(path)
    records: list[dict] = []
    for slide_index, slide in enumerate(presentation.slides, start=1):
        parts: list[str] = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                parts.append(shape.text)
        text = clean_text("\n".join(parts))
        records.append(
            {
                "course": course,
                "file_name": path.name,
                "file_path": str(path),
                "source_type": "pptx",
                "page": -1,
                "slide": slide_index,
                "section": "",
                "text": text,
                "native_char_count": len(text),
                "char_count": len(text),
                "extraction_method": "native",
                "error": "",
            }
        )
    return records


def inspect_pptx(path: Path, course: str) -> dict:
    try:
        presentation = _load_presentation(path)
        lengths = []
        for slide in presentation.slides:
            text = clean_text("\n".join(shape.text for shape in slide.shapes if hasattr(shape, "text")))
            lengths.append(len(text))
    except Exception as exc:
        return {
            "course": course,
            "file_name": path.name,
            "file_type": "pptx",
            "unit_count": 0,
            "native_read_units": 0,
            "ocr_required_units": 0,
            "low_text_units": 0,
            "total_chars": 0,
            "avg_chars_per_unit": 0,
            "status": "unsupported_or_error",
            "error": str(exc),
        }

    total_chars = sum(lengths)
    unit_count = len(lengths)
    return {
        "course": course,
        "file_name": path.name,
        "file_type": "pptx",
        "unit_count": unit_count,
        "native_read_units": sum(length > 0 for length in lengths),
        "ocr_required_units": 0,
        "low_text_units": sum(length < 30 for length in lengths),
        "total_chars": total_chars,
        "avg_chars_per_unit": round(total_chars / unit_count, 1) if unit_count else 0,
        "status": "usable_native" if total_chars else "poor_quality",
        "error": "",
    }
