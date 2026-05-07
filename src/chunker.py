from __future__ import annotations

import re
import unicodedata

from . import config
from .text_cleaner import clean_text


def slugify(value: str, max_length: int = 80) -> str:
    value = value.translate(
        str.maketrans(
            {
                "ç": "c",
                "Ç": "C",
                "ğ": "g",
                "Ğ": "G",
                "ı": "i",
                "I": "I",
                "İ": "I",
                "ö": "o",
                "Ö": "O",
                "ş": "s",
                "Ş": "S",
                "ü": "u",
                "Ü": "U",
            }
        )
    )
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_value = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_value).strip("_").lower()
    return (ascii_value or "document")[:max_length].strip("_")


def split_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    text = clean_text(text)
    if not text:
        return []
    chunk_size = chunk_size or config.CHUNK_SIZE_CHARS
    overlap = overlap if overlap is not None else config.CHUNK_OVERLAP_CHARS
    if len(text) <= chunk_size:
        return [text] if len(text) >= config.MIN_CHUNK_CHARS else []

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
            if boundary > start + int(chunk_size * 0.6):
                end = boundary + 1
        chunk = clean_text(text[start:end])
        if len(chunk) >= config.MIN_CHUNK_CHARS:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def make_chunk_id(record: dict, chunk_index: int) -> str:
    course = slugify(str(record.get("course", "course")), 30)
    file_stem = slugify(str(record.get("file_name", "document")).rsplit(".", 1)[0])
    source_type = record.get("source_type")
    if source_type == "pdf":
        location = f"p{int(record.get('page') or -1):03d}"
    elif source_type == "pptx":
        location = f"s{int(record.get('slide') or -1):03d}"
    else:
        location = f"sec{int(record.get('section_index') or 0):03d}"
    return f"{course}_{file_stem}_{location}_c{chunk_index:02d}"


def chunk_record(record: dict) -> list[dict]:
    chunks = split_text(str(record.get("text") or ""))
    output: list[dict] = []
    for index, text in enumerate(chunks, start=1):
        metadata = {key: value for key, value in record.items() if key != "text"}
        metadata["chunk_index"] = index
        metadata["chunk_id"] = make_chunk_id(record, index)
        output.append({**metadata, "text": text})
    return output


def chunk_records(records: list[dict]) -> list[dict]:
    chunks: list[dict] = []
    seen: set[str] = set()
    for record in records:
        for chunk in chunk_record(record):
            chunk_id = chunk["chunk_id"]
            if chunk_id in seen:
                suffix = 2
                base = chunk_id
                while f"{base}_{suffix}" in seen:
                    suffix += 1
                chunk["chunk_id"] = f"{base}_{suffix}"
            seen.add(chunk["chunk_id"])
            chunks.append(chunk)
    return chunks
