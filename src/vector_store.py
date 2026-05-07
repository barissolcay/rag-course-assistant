from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from . import config


CHROMA_METADATA_KEYS = (
    "course",
    "file_name",
    "source_type",
    "page",
    "slide",
    "section",
    "chunk_index",
    "chunk_id",
    "extraction_method",
)


def _import_chromadb():
    try:
        import chromadb
    except ImportError as exc:
        raise RuntimeError("chromadb is required for vector storage") from exc
    return chromadb


def _normalize_metadata(chunk: dict[str, Any]) -> dict[str, str | int | float | bool]:
    metadata: dict[str, str | int | float | bool] = {}
    for key in CHROMA_METADATA_KEYS:
        value = chunk.get(key)
        if value is None:
            value = -1 if key in {"page", "slide", "chunk_index"} else ""
        if isinstance(value, Path):
            value = str(value)
        if not isinstance(value, (str, int, float, bool)):
            value = str(value)
        metadata[key] = value
    return metadata


class VectorStore:
    def __init__(self, persist_dir: Path | None = None, collection_name: str | None = None):
        chromadb = _import_chromadb()
        self.persist_dir = persist_dir or config.CHROMA_DB_DIR
        self.collection_name = collection_name or config.CHROMA_COLLECTION_NAME
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))
        self.collection = self.client.get_or_create_collection(name=self.collection_name)

    def count(self) -> int:
        return int(self.collection.count())

    def add_chunks(self, chunks: list[dict], embeddings: list[list[float]], batch_size: int = 500) -> int:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must have the same length")
        for start in range(0, len(chunks), batch_size):
            batch_chunks = chunks[start : start + batch_size]
            batch_embeddings = embeddings[start : start + batch_size]
            self.collection.upsert(
                ids=[chunk["chunk_id"] for chunk in batch_chunks],
                documents=[chunk["text"] for chunk in batch_chunks],
                metadatas=[_normalize_metadata(chunk) for chunk in batch_chunks],
                embeddings=batch_embeddings,
            )
        return len(chunks)

    def query(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        course_filter: str | None = None,
    ) -> list[dict]:
        where = {"course": course_filter} if course_filter else None
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        output: list[dict] = []
        for document, metadata, distance in zip(documents, metadatas, distances):
            score = 1.0 / (1.0 + float(distance)) if distance is not None else 0.0
            output.append({"text": document, "score": score, **(metadata or {})})
        return output


def reset_index(persist_dir: Path | None = None, collection_name: str | None = None, delete_files: bool = False) -> None:
    persist_dir = persist_dir or config.CHROMA_DB_DIR
    collection_name = collection_name or config.CHROMA_COLLECTION_NAME
    if delete_files and persist_dir.exists():
        shutil.rmtree(persist_dir)
        persist_dir.mkdir(parents=True, exist_ok=True)
        return
    chromadb = _import_chromadb()
    client = chromadb.PersistentClient(path=str(persist_dir))
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
