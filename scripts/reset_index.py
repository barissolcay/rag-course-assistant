from __future__ import annotations

import argparse

import _bootstrap  # noqa: F401

from src.vector_store import reset_index


def main() -> int:
    parser = argparse.ArgumentParser(description="Reset the ChromaDB course materials index.")
    parser.add_argument("--delete-files", action="store_true", help="Delete the vector_db/chroma directory contents.")
    args = parser.parse_args()
    reset_index(delete_files=args.delete_files)
    print("ChromaDB index reset complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
