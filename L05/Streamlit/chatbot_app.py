

import json
import time

import streamlit as st

from flashcards import generate_flashcards
from llm_client import PROVIDERS, available_providers, list_local_models, stream
from logger import read_calls
from prompts import PERSONAS, build_system_prompt

st.set_page_config(page_title="Applied AI chat", page_icon=":speech_balloon:", layout="wide")


# --- state ----------------------------------------------------------------------------------

def init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "persona" not in st.session_state:
        st.session_state.persona = "Teaching assistant"
    if "stats" not in st.session_state:
        st.session_state.stats = {"calls": 0, "last_seconds": 0.0}


def reset_chat() -> None:
    st.session_state.messages = []


init_state()


# --- sidebar: settings ------------------------------------------------------------------------

with st.sidebar:
    st.header("Settings")

    local_models = list_local_models()
    providers = available_providers()
    if not local_models:
        st.warning("Ollama is not running or has no models. Start Ollama and run `ollama pull gemma3:4b`.")

    provider = st.selectbox("Provider", providers, index=0 if providers else None,
                            help="Cloud providers appear only if a key is set in .env or secrets")
    if provider == "ollama":
        model = st.selectbox("Model", local_models or ["gemma3:4b"])
    else:
        model = st.text_input("Model", value=PROVIDERS[provider]["model"])

    max_words = st.number_input("Max words per answer (0 = no limit)", 0, 500, 0, 50)

    persona = st.selectbox("Persona", list(PERSONAS.keys()))
    if persona != st.session_state.persona:        # persona change -> fresh conversation
        st.session_state.persona = persona
        reset_chat()

    st.divider()
    c1, c2 = st.columns(2)
    c1.metric("Calls", st.session_state.stats["calls"])
    c2.metric("Last call", f"{st.session_state.stats['last_seconds']:.1f} s")

    if st.button("Clear chat", width="stretch"):
        reset_chat()
        st.rerun()

    history_json = json.dumps(st.session_state.messages, indent=2, ensure_ascii=False)
    st.download_button("Export chat (JSON)", history_json, "chat.json", "application/json",
                       width="stretch")
    uploaded = st.file_uploader("Load a chat", type=["json"])
    if uploaded is not None and st.button("Replace history with file"):
        st.session_state.messages = json.loads(uploaded.read().decode("utf-8"))
        st.rerun()


# --- tabs ----------------------------------------------------------------------------------------

tab_chat, tab_cards, tab_log = st.tabs(["Chat", "Flashcards", "Call log"])

with tab_chat:
    st.subheader(f"Chat with {model} ({provider})")

    for m in st.session_state.messages:                     # render history
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Ask something", key="chat_input"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        system = build_system_prompt(persona, max_words or None)
        messages = [{"role": "system", "content": system}] + st.session_state.messages

        with st.chat_message("assistant"):
            start = time.perf_counter()
            try:
                answer = st.write_stream(stream(messages, provider=provider, model=model))
            except Exception as err:                        # Ollama down, bad key, no model...
                st.error(f"The model call failed: {err}")
                st.info("Is Ollama running? Is the model pulled? Is the API key set?")
                st.session_state.messages.pop()             # drop the unanswered user turn
                st.stop()
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.session_state.stats["calls"] += 1
        st.session_state.stats["last_seconds"] = time.perf_counter() - start
        st.rerun()                                          # refresh the sidebar metrics

with tab_cards:
    st.subheader("Flashcards from your notes")
    st.caption("Structured output (Lecture 02): the model must return a FlashcardSet schema. Local models only.")
    notes = st.text_area("Paste your notes", height=200,
                         placeholder="Paste a few paragraphs of lecture notes...")
    n = st.slider("Number of cards", 3, 10, 5)
    if st.button("Generate flashcards", disabled=not notes.strip()):
        with st.spinner("Generating..."):
            try:
                card_set = generate_flashcards(notes, model=model if provider == "ollama" else "gemma3:4b", n=n)
                st.session_state.cards = card_set
            except Exception as err:
                st.error(f"Could not generate flashcards: {err}")

    if card_set := st.session_state.get("cards"):
        st.markdown(f"**Topic:** {card_set.topic}")
        for i, card in enumerate(card_set.cards, 1):
            with st.expander(f"{i}. [{card.difficulty}] {card.question}"):
                st.write(card.answer)
        st.download_button("Download cards (JSON)", card_set.model_dump_json(indent=2),
                           "flashcards.json", "application/json")

with tab_log:
    st.subheader("Last model calls (calls.jsonl)")
    calls = read_calls(limit=20)
    if calls:
        st.dataframe(calls, width="stretch")
    else:
        st.info("No calls logged yet.")
