from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _float_env(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default


DATA_RAW_DIR = ROOT_DIR / "data" / "raw"
DATA_PROCESSED_DIR = ROOT_DIR / "data" / "processed"
EXTRACTED_TEXTS_DIR = DATA_PROCESSED_DIR / "extracted_texts"
CHUNKS_DIR = DATA_PROCESSED_DIR / "chunks"
REPORTS_DIR = DATA_PROCESSED_DIR / "reports"

CHROMA_DB_DIR = ROOT_DIR / os.getenv("CHROMA_DB_DIR", "vector_db/chroma")
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "course_materials")

MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_BASE_URL = os.getenv("MINIMAX_BASE_URL", "https://api.minimax.io/v1")
MINIMAX_MODEL = os.getenv("MINIMAX_MODEL", "MiniMax-M2.7")

EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME",
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
)
ALTERNATIVE_EMBEDDING_MODEL_NAME = os.getenv("ALTERNATIVE_EMBEDDING_MODEL_NAME", "BAAI/bge-m3")

DEFAULT_TOP_K = _int_env("DEFAULT_TOP_K", 5)
DEFAULT_ANSWER_LANGUAGE = os.getenv("DEFAULT_ANSWER_LANGUAGE", "auto")
ALLOWED_TOP_K = (3, 5, 8, 10)
MIN_RETRIEVAL_SCORE = _float_env("MIN_RETRIEVAL_SCORE", 0.45)

CHUNK_SIZE_CHARS = _int_env("CHUNK_SIZE_CHARS", 3600)
CHUNK_OVERLAP_CHARS = _int_env("CHUNK_OVERLAP_CHARS", 550)
MIN_CHUNK_CHARS = _int_env("MIN_CHUNK_CHARS", 200)

MIN_TEXT_LENGTH_FOR_NATIVE_EXTRACTION = _int_env("MIN_TEXT_LENGTH_FOR_NATIVE_EXTRACTION", 100)
ENABLE_OCR_FALLBACK = _bool_env("ENABLE_OCR_FALLBACK", True)
OCR_LANGUAGES = os.getenv("OCR_LANGUAGES", "eng+tur")
OCR_ZOOM = 2.0

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".pptx"}
COURSE_LABELS = {
    "all": "Tüm dersler",
    "ai": "AI",
    "bioinformatics": "Bioinformatics",
    "nlp": "NLP",
    "isg": "İş Sağlığı ve Güvenliği",
}


def ensure_runtime_dirs() -> None:
    for path in (EXTRACTED_TEXTS_DIR, CHUNKS_DIR, REPORTS_DIR, CHROMA_DB_DIR):
        path.mkdir(parents=True, exist_ok=True)


def resolve_course_filter(course_label_or_key: str | None) -> str | None:
    if not course_label_or_key or course_label_or_key == "all" or course_label_or_key == COURSE_LABELS["all"]:
        return None
    for key, label in COURSE_LABELS.items():
        if course_label_or_key == key or course_label_or_key == label:
            return None if key == "all" else key
    return course_label_or_key
