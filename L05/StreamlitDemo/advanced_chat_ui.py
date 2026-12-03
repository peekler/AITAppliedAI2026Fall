import streamlit as st

from llm_client import stream

PRESET_PROMPTS = [
    "What model are you?",
    "What is the current time?",
    "What is the capital of Hungary?",
]


def apply_preset() -> None:
    """Populate the chat input with the chosen preset without submitting it."""
    selected = st.session_state.get("preset_prompt")
    if selected:
        st.session_state["chat_input"] = selected
        st.session_state["preset_prompt"] = None


st.title("Minimal chat")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a concise assistant."}
    ]

chat_container = st.container()

# 1. render the history (skip the system prompt)
with chat_container:
    for m in st.session_state.messages:
        if m["role"] != "system":
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

# 2. preset selector above the chat input
with st.bottom:
    st.selectbox(
        "Preset prompts",
        PRESET_PROMPTS,
        index=None,
        placeholder="Select a preset question...",
        key="preset_prompt",
        on_change=apply_preset,
        label_visibility="collapsed",
    )
    prompt = st.chat_input("Ask something", key="chat_input")

# 3. handle the submitted message
if prompt:
    with chat_container:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 4. stream the answer and keep it
        with st.chat_message("assistant"):
            answer = st.write_stream(stream(st.session_state.messages, provider="gemini"))
        st.session_state.messages.append({"role": "assistant", "content": answer})
