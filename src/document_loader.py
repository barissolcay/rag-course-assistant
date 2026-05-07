from __future__ import annotations

from pathlib import Path

from . import config
from .docx_loader import inspect_docx, load_docx
from .pdf_loader import inspect_pdf, load_pdf
from .pptx_loader import inspect_pptx, load_pptx


def iter_source_files(data_dir: Path | None = None) -> list[Path]:
    root = data_dir or config.DATA_RAW_DIR
    if not root.exists():
        return []
    return sorted(
        path
        for path in root.glob("*/*")
        if path.is_file() and path.suffix.lower() in config.SUPPORTED_EXTENSIONS
    )


def course_from_path(path: Path) -> str:
    return path.parent.name


def load_document(path: Path) -> list[dict]:
    course = course_from_path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return load_pdf(path, course)
    if suffix == ".docx":
        return load_docx(path, course)
    if suffix == ".pptx":
        return load_pptx(path, course)
    return []


def load_all_documents(data_dir: Path | None = None) -> list[dict]:
    records: list[dict] = []
    for path in iter_source_files(data_dir):
        try:
            records.extend(load_document(path))
        except Exception as exc:
            records.append(
                {
                    "course": course_from_path(path),
                    "file_name": path.name,
                    "file_path": str(path),
                    "source_type": path.suffix.lower().lstrip("."),
                    "page": -1,
                    "slide": -1,
                    "section": "",
                    "text": "",
                    "native_char_count": 0,
                    "char_count": 0,
                    "extraction_method": "error",
                    "error": str(exc),
                }
            )
    return records


def inspect_document(path: Path) -> dict:
    course = course_from_path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return inspect_pdf(path, course)
    if suffix == ".docx":
        return inspect_docx(path, course)
    if suffix == ".pptx":
        return inspect_pptx(path, course)
    return {
        "course": course,
        "file_name": path.name,
        "file_type": suffix.lstrip(".") or "unknown",
        "unit_count": 0,
        "native_read_units": 0,
        "ocr_required_units": 0,
        "low_text_units": 0,
        "total_chars": 0,
        "avg_chars_per_unit": 0,
        "status": "unsupported_or_error",
        "error": "Unsupported extension",
    }
