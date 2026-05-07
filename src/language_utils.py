from __future__ import annotations


TURKISH_CHARS = set("çğıöşüÇĞİÖŞÜ")
TURKISH_HINTS = {
    "nedir",
    "nasıl",
    "neden",
    "hangi",
    "açıkla",
    "değerlendirmesi",
    "iş",
    "sağlığı",
    "güvenliği",
}


def detect_language(text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return "tr"
    if any(char in TURKISH_CHARS for char in stripped):
        return "tr"
    lower_words = set(stripped.lower().split())
    if lower_words & TURKISH_HINTS:
        return "tr"
    try:
        from langdetect import detect

        detected = detect(stripped)
        return "tr" if detected == "tr" else "en"
    except Exception:
        return "en"


def resolve_answer_language(question: str, selected_language: str = "auto") -> str:
    normalized = (selected_language or "auto").strip().lower()
    if normalized in {"türkçe", "turkish", "tr"}:
        return "tr"
    if normalized in {"english", "ingilizce", "en"}:
        return "en"
    return detect_language(question)


def language_instruction(language_code: str) -> str:
    return "Türkçe" if language_code == "tr" else "English"
