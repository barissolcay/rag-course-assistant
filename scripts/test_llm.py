from __future__ import annotations

import _bootstrap  # noqa: F401

from src.llm_client import MiniMaxClient


def main() -> int:
    client = MiniMaxClient()
    response = client.chat(
        [
            {"role": "system", "content": "You are a concise test assistant."},
            {"role": "user", "content": "Reply with one short sentence: MiniMax connection works."},
        ]
    )
    if response.error:
        print(response.error)
        return 1
    print(response.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
