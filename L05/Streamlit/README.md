# Applied AI - Lecture 03 example project

Streamlit fundamentals and the chat app that is the baseline for Assignment 1.

## Setup

```
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull gemma3:4b
cp .env.example .env               # optional: cloud keys
```

## Run

```
streamlit run 01_hello.py          # the smallest app
streamlit run 02_widgets_tour.py   # text, inputs, layout, dialog, status
streamlit run 03_session_state.py  # state, caching, fragments
streamlit run 04_chat_minimal.py   # chat with history and streaming (25 lines)
streamlit run chatbot_app.py       # the finished app
```

## Files

| File | What it is |
|---|---|
| `chatbot_app.py` | the finished app: sidebar settings, streaming chat, flashcards tab, call log |
| `llm_client.py` | provider switch (ollama / openai / gemini), streaming, `list_local_models()` |
| `prompts.py` | personas and prompt templates; the system prompt is built from state |
| `flashcards.py` | structured output (pydantic schema) with a retry budget |
| `logger.py` | one JSON line per model call in `calls.jsonl` |
| `.streamlit/secrets.toml.example` | secrets format for Streamlit Community Cloud |

## Deploying to Streamlit Community Cloud

1. Push the project (without `.venv`, `.env`, `calls.jsonl`) to a GitHub repository.
2. On share.streamlit.io: New app -> pick the repo, branch and `chatbot_app.py`.
3. Paste your keys into the app's Secrets (TOML, see `secrets.toml.example`).
4. The cloud app cannot reach your laptop's Ollama: use a cloud provider there.
