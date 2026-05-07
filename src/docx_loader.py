from __future__ import annotations

from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

from .text_cleaner import clean_text


WORD_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def _python_docx_paragraphs(path: Path) -> list[tuple[str, str]]:
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("python-docx is not installed") from exc
    document = Document(path)
    return [
        (clean_text(paragraph.text), (paragraph.style.name if paragraph.style else ""))
        for paragraph in document.paragraphs
        if clean_text(paragraph.text)
    ]


def _xml_docx_paragraphs(path: Path) -> list[tuple[str, str]]:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    tree = ET.fromstring(xml)
    paragraphs: list[tuple[str, str]] = []
    for paragraph in tree.findall(".//w:p", WORD_NS):
        text = clean_text("".join(node.text or "" for node in paragraph.findall(".//w:t", WORD_NS)))
        if text:
            paragraphs.append((text, ""))
    return paragraphs


def _read_paragraphs(path: Path) -> list[tuple[str, str]]:
    try:
        return _python_docx_paragraphs(path)
    except RuntimeError:
        return _xml_docx_paragraphs(path)


def load_docx(path: Path, course: str) -> list[dict]:
    paragraphs = _read_paragraphs(path)
    records: list[dict] = []
    current_section = ""
    section_index = 0
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        text = clean_text("\n".join(buffer))
        if text:
            records.append(
                {
                    "course": course,
                    "file_name": path.name,
                    "file_path": str(path),
                    "source_type": "docx",
                    "page": -1,
                    "slide": -1,
                    "section": current_section,
                    "section_index": section_index,
                    "text": text,
                    "native_char_count": len(text),
                    "char_count": len(text),
                    "extraction_method": "native",
                    "error": "",
                }
            )
        buffer = []

    for text, style_name in paragraphs:
        style_name = style_name.lower()
        if style_name.startswith("heading") or style_name.startswith("başlık"):
            flush()
            current_section = text
            section_index += 1
            buffer.append(text)
        else:
            buffer.append(text)
    flush()
    return records


def inspect_docx(path: Path, course: str) -> dict:
    try:
        paragraphs = [text for text, _ in _read_paragraphs(path)]
    except Exception as exc:
        return {
            "course": course,
            "file_name": path.name,
            "file_type": "docx",
            "unit_count": 0,
            "native_read_units": 0,
            "ocr_required_units": 0,
            "low_text_units": 0,
            "total_chars": 0,
            "avg_chars_per_unit": 0,
            "status": "unsupported_or_error",
            "error": str(exc),
        }

    total_chars = sum(len(text) for text in paragraphs)
    unit_count = len(paragraphs)
    return {
        "course": course,
        "file_name": path.name,
        "file_type": "docx",
        "unit_count": unit_count,
        "native_read_units": unit_count,
        "ocr_required_units": 0,
        "low_text_units": sum(len(text) < 30 for text in paragraphs),
        "total_chars": total_chars,
        "avg_chars_per_unit": round(total_chars / unit_count, 1) if unit_count else 0,
        "status": "usable_native" if total_chars else "poor_quality",
        "error": "",
    }
