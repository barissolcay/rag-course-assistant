from __future__ import annotations

import json

import _bootstrap  # noqa: F401

from src import config
from src.chunker import chunk_records
from src.document_loader import load_all_documents
from src.embedder import embed_texts
from src.vector_store import VectorStore, reset_index


def main() -> int:
    config.ensure_runtime_dirs()
    print("Loading documents...")
    records = load_all_documents()
    extracted_path = config.EXTRACTED_TEXTS_DIR / "extracted_records.json"
    extracted_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Extracted records: {len(records)}")

    print("Chunking...")
    chunks = chunk_records(records)
    chunks_path = config.CHUNKS_DIR / "chunks.json"
    chunks_path.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Chunks: {len(chunks)}")
    if not chunks:
        print("No chunks were created; index was not built.")
        return 1

    print("Resetting collection...")
    reset_index(delete_files=False)

    print("Embedding chunks...")
    embeddings = embed_texts([chunk["text"] for chunk in chunks])

    print("Writing ChromaDB index...")
    store = VectorStore()
    store.add_chunks(chunks, embeddings)
    print(f"Index ready. Collection count: {store.count()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
