from __future__ import annotations

import argparse

import _bootstrap  # noqa: F401

from src.retriever import Retriever
from src.source_formatter import format_source, source_preview


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a retrieval smoke test.")
    parser.add_argument("question", nargs="?", default="Self-attention mekanizması nedir?")
    parser.add_argument("--course", default=None)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    sources = Retriever().retrieve(args.question, course_filter=args.course, top_k=args.top_k)
    if not sources:
        print("No sources found.")
        return 1
    for index, source in enumerate(sources, start=1):
        print(format_source(source, index, include_score=True, include_extraction=True))
        print(source_preview(source, 300))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
