from __future__ import annotations

import re
from dataclasses import dataclass

from . import config


@dataclass
class LLMResponse:
    text: str
    error: str = ""


class MiniMaxClient:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float = 60.0,
    ):
        self.api_key = api_key if api_key is not None else config.MINIMAX_API_KEY
        self.base_url = base_url or config.MINIMAX_BASE_URL
        self.model = model or config.MINIMAX_MODEL
        self.timeout = timeout

    def _client(self):
        if not self.api_key:
            raise RuntimeError("MINIMAX_API_KEY is not configured")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("openai package is required for MiniMax calls") from exc
        return OpenAI(api_key=self.api_key, base_url=self.base_url, timeout=self.timeout)

    def chat(self, messages: list[dict], temperature: float = 0.2) -> LLMResponse:
        try:
            response = self._client().chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
            )
            text = sanitize_model_text(response.choices[0].message.content or "")
            if not text:
                return LLMResponse("", "Modelden geçerli cevap alınamadı.")
            return LLMResponse(text)
        except Exception as exc:
            return LLMResponse("", f"MiniMax API hatası: {exc}")


def sanitize_model_text(text: str) -> str:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"</?think>", "", text, flags=re.IGNORECASE)
    return text.strip()
