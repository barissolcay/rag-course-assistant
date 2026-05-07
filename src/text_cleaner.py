from __future__ import annotations

import re


_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_HYPHENATED_LINE_BREAK = re.compile(r"(\w)-\s*\n\s*(\w)")
_MULTIPLE_SPACES = re.compile(r"[ \t]+")
_MANY_NEWLINES = re.compile(r"\n{3,}")


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = text.replace("\ufeff", "").replace("\u00a0", " ")
    text = _CONTROL_CHARS.sub(" ", text)
    text = _HYPHENATED_LINE_BREAK.sub(r"\1\2", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [_MULTIPLE_SPACES.sub(" ", line).strip() for line in text.split("\n")]
    text = "\n".join(line for line in lines if line)
    text = _MANY_NEWLINES.sub("\n\n", text)
    return text.strip()


def text_is_usable(text: str | None, min_chars: int) -> bool:
    return len(clean_text(text)) >= min_chars


def preview_text(text: str, max_chars: int = 500) -> str:
    cleaned = clean_text(text).replace("\n", " ")
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 3].rstrip() + "..."
