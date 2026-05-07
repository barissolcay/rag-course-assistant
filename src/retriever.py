from __future__ import annotations

import re

from . import config
from .embedder import embed_query
from .vector_store import VectorStore


TURKISH_STOPWORDS = {
    "bir",
    "bu",
    "ve",
    "veya",
    "ile",
    "icin",
    "için",
    "nedir",
    "kısaca",
    "kisaca",
    "acikla",
    "açıkla",
    "the",
    "is",
    "what",
    "are",
    "of",
    "in",
    "to",
}


def _tokens(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9]+", text.lower())
        if len(token) > 2 and token not in TURKISH_STOPWORDS
    ]


def _lexical_score(question: str, source: dict) -> float:
    text = str(source.get("text", "")).lower()
    query_tokens = _tokens(question)
    if not query_tokens:
        return 0.0

    score = 0.0
    phrase = " ".join(query_tokens)
    if phrase and phrase in text:
        score += 0.5

    ngrams = [" ".join(query_tokens[i : i + 2]) for i in range(max(0, len(query_tokens) - 1))]
    score += 0.25 * sum(1 for ngram in ngrams if ngram in text)

    unique_tokens = set(query_tokens)
    matched_tokens = sum(1 for token in unique_tokens if token in text)
    score += 0.35 * (matched_tokens / max(1, len(unique_tokens)))
    return min(score, 1.0)


class Retriever:
    def __init__(self, vector_store: VectorStore | None = None):
        self.vector_store = vector_store or VectorStore()

    def retrieve(self, question: str, course_filter: str | None = None, top_k: int | None = None) -> list[dict]:
        if not question.strip():
            return []
        top_k = top_k or config.DEFAULT_TOP_K
        query_embedding = embed_query(question)
        candidate_count = max(top_k * 4, 20)
        candidates = self.vector_store.query(query_embedding, top_k=candidate_count, course_filter=course_filter)
        for source in candidates:
            source["semantic_score"] = float(source.get("score", 0.0))
            source["lexical_score"] = _lexical_score(question, source)
            source["score"] = min(1.0, source["semantic_score"] + source["lexical_score"])
        candidates.sort(key=lambda source: float(source.get("score", 0.0)), reverse=True)
        return candidates[:top_k]
