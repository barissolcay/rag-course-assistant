from __future__ import annotations

from . import config
from .language_utils import resolve_answer_language
from .llm_client import MiniMaxClient
from .prompt_builder import build_messages
from .retriever import Retriever


NOT_FOUND_TR = "Bu bilgi verilen ders materyallerinde bulunamadı."
NOT_FOUND_EN = "This information was not found in the provided course materials."


class RAGPipeline:
    def __init__(self, retriever: Retriever | None = None, llm_client: MiniMaxClient | None = None):
        self.retriever = retriever or Retriever()
        self.llm_client = llm_client or MiniMaxClient()

    def answer_question(
        self,
        question: str,
        course_filter: str | None = None,
        top_k: int = config.DEFAULT_TOP_K,
        answer_language: str = "auto",
    ) -> dict:
        language = resolve_answer_language(question, answer_language)
        if not question.strip():
            return {"answer": "", "sources": [], "error": "Soru boş olamaz.", "answer_language": language}

        sources = self.retriever.retrieve(question, course_filter=course_filter, top_k=top_k)
        sources = [
            source
            for source in sources
            if float(source.get("score", 0.0)) >= config.MIN_RETRIEVAL_SCORE
        ]
        if not sources:
            return {
                "answer": NOT_FOUND_TR if language == "tr" else NOT_FOUND_EN,
                "sources": [],
                "error": "",
                "answer_language": language,
            }

        messages = build_messages(question, sources, language)
        response = self.llm_client.chat(messages)
        return {
            "answer": response.text if response.text else (NOT_FOUND_TR if language == "tr" else NOT_FOUND_EN),
            "sources": sources,
            "error": response.error,
            "answer_language": language,
        }
