from __future__ import annotations

from . import config
from .text_cleaner import preview_text


def course_label(course: str | None) -> str:
    return config.COURSE_LABELS.get(course or "", course or "Unknown")


def source_location(source: dict) -> str:
    source_type = source.get("source_type")
    if source_type == "pdf" and int(source.get("page") or -1) > 0:
        return f"sayfa {source.get('page')}, chunk {source.get('chunk_index')}"
    if source_type == "pptx" and int(source.get("slide") or -1) > 0:
        return f"slayt {source.get('slide')}, chunk {source.get('chunk_index')}"
    section = source.get("section") or ""
    if section:
        return f"{section}, chunk {source.get('chunk_index')}"
    return f"chunk {source.get('chunk_index')}"


def format_source(source: dict, index: int, include_score: bool = False, include_extraction: bool = False) -> str:
    parts = [
        f"[{index}]",
        course_label(str(source.get("course", ""))),
        str(source.get("file_name", "")),
        source_location(source),
    ]
    if include_score:
        parts.append(f"skor {float(source.get('score', 0.0)):.3f}")
    if include_extraction:
        parts.append(f"extraction {source.get('extraction_method', '')}")
    return " / ".join(part for part in parts if part)


def format_sources_for_prompt(sources: list[dict]) -> str:
    blocks = []
    for index, source in enumerate(sources, start=1):
        blocks.append(
            "\n".join(
                [
                    f"[Kaynak {index}]",
                    f"Ders: {course_label(str(source.get('course', '')))}",
                    f"Dosya: {source.get('file_name', '')}",
                    f"Sayfa/Chunk: {source_location(source)}",
                    f"Extraction: {source.get('extraction_method', '')}",
                    "Metin:",
                    str(source.get("text", "")),
                ]
            )
        )
    return "\n\n".join(blocks)


def source_preview(source: dict, max_chars: int = 600) -> str:
    return preview_text(str(source.get("text", "")), max_chars=max_chars)
