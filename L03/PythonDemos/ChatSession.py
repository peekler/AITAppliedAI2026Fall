"""
ChatSession: a small reusable class that keeps the conversation history
and streams answers from a local Ollama server.

Two implementationss of the same call, so you can see there is no magic:
  - stream_with_library(): the official `ollama` Python package
  - stream_with_requests(): plain HTTP with `requests`
"""

import json
from typing import Iterator

import ollama

OLLAMA_URL = "http://localhost:11434"


class ChatSession:
    def __init__(self, model: str = "gemma3:4b", system_prompt: str = "",
                 temperature: float = 0.7, num_ctx: int = 4096):
        self.model = model
        self.temperature = temperature
        self.num_ctx = num_ctx
        self.messages: list[dict] = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})
        self.last_stats: dict = {}

    # --- history management ---------------------------------------------

    def clear(self, keep_system: bool = True) -> None:
        self.messages = [m for m in self.messages
                         if keep_system and m["role"] == "system"]

    def set_system_prompt(self, text: str) -> None:
        self.messages = [m for m in self.messages if m["role"] != "system"]
        self.messages.insert(0, {"role": "system", "content": text})

    # --- option A: the ollama library -------------------------------------

    def stream_with_library(self, user_text: str) -> Iterator[str]:
        """Yields the answer piece by piece and stores the full reply."""
        self.messages.append({"role": "user", "content": user_text})
        reply = ""
        stream = ollama.chat(
            model=self.model,
            messages=self.messages,
            stream=True,
            options={"temperature": self.temperature, "num_ctx": self.num_ctx},
        )
        for chunk in stream:
            piece = chunk["message"]["content"]
            reply += piece
            yield piece
            if chunk.get("done"):
                self.last_stats = {
                    "eval_count": chunk.get("eval_count"),
                    "eval_duration_ns": chunk.get("eval_duration"),
                }
        self.messages.append({"role": "assistant", "content": reply})

    # --- a tiny metric ------------------------------------------------------

    def tokens_per_second(self) -> float | None:
        n = self.last_stats.get("eval_count")
        ns = self.last_stats.get("eval_duration_ns")
        if n and ns:
            return n / (ns / 1e9)
        return None   