
import streamlit as st

from llm_client import stream
 
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": "You are a concise assistant."}]
 
for m in st.session_state.messages:                       # 1. render the history
    if m["role"] != "system":
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
 
if prompt := st.chat_input("Ask something"):              # 2. new user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):                    # 3. stream the answer and keep it
        answer = st.write_stream(stream(st.session_state.messages))
    st.session_state.messages.append({"role": "assistant", "content": answer})
