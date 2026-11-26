"""
Applied AI - Lecture 02
One client, three providers: Ollama (local), OpenAI, Gemini.

All three speak the OpenAI chat-completions wire format, so the only
difference is base_url, api_key and the model name. Configuration comes
from environment variables (see .env.example), never from the code.

    PROVIDER=ollama  python llm_client.py
    PROVIDER=openai  python llm_client.py
"""

import os
from typing import Iterator

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                                   # reads .env into os.environ (if present)

PROVIDERS = {
    "ollama": dict(base_url="http://localhost:11434/v1",
                   api_key="ollama",                                   # required, ignored
                   model=os.getenv("OLLAMA_MODEL", "gemma3:4b")),
    "openai": dict(base_url=None,                                       # library default
                   api_key=os.getenv("OPENAI_API_KEY"),
                   model=os.getenv("OPENAI_MODEL", "gpt-5-mini")),
    "gemini": dict(base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                   api_key=os.getenv("GEMINI_API_KEY"),
                   model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash")),
}


def make_client(provider: str | None = None) -> tuple[OpenAI, str]:
    name = provider or os.getenv("PROVIDER", "ollama")
    cfg = PROVIDERS[name]
    if not cfg["api_key"]:
        raise RuntimeError(f"No API key for {name}: set it in .env")
    client = OpenAI(base_url=cfg["base_url"], api_key=cfg["api_key"])
    return client, cfg["model"]


def chat(messages: list[dict], provider: str | None = None, temperature: float = 0.7) -> str:
    client, model = make_client(provider)
    response = client.chat.completions.create(model=model, messages=messages,
                                              temperature=temperature)
    return response.choices[0].message.content


def stream(messages: list[dict], provider: str | None = None, temperature: float = 0.7) -> Iterator[str]:
    client, model = make_client(provider)
    for chunk in client.chat.completions.create(model=model, messages=messages,
                                                temperature=temperature, stream=True):
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta


if __name__ == "__main__":
    provider = os.getenv("PROVIDER", "gemini")
    print(f"provider = {provider}")
    messages = [{"role": "system", "content": "You are a concise assistant."},
                {"role": "user", "content": "Why run a language model locally? Two reasons, one line each."}]
    for piece in stream(messages):
        print(piece, end="", flush=True)
    print()
