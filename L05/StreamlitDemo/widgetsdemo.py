
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Widgets tour", layout="wide")
st.title("Streamlit widgets tour")

tab_text, tab_inputs, tab_layout = st.tabs(["Text and data", "Inputs", "Layout"])

# --- Text and data elements ---------------------------------------------------
with tab_text:
    st.header("Text and data")
    st.markdown("**Markdown** works: *italic*, `code`, [links](https://streamlit.io)")
    st.code('print("st.code shows code with highlighting")', language="python")
    st.json({"model": "gemma3:4b", "temperature": 0.7})

    df = pd.DataFrame({"model": ["gemma3:1b", "gemma3:4b", "qwen3.5:4b"],
                       "download_gb": [0.8, 3.4, 3.5],
                       "tok_per_s": [96, 39, 35]})
    st.dataframe(df, width="stretch")
    st.bar_chart(df.set_index("model")["tok_per_s"])

    c1, c2, c3 = st.columns(3)
    c1.metric("Tokens/s", "38.7", "+2.1")
    c2.metric("Time to first token", "0.31 s", "-0.05 s")
    c3.metric("Context", "4096")

# --- Input widgets ---------------------------------------------------------------
with tab_inputs:
    st.header("Inputs: every widget returns its current value")
    name = st.text_input("Your name", placeholder="type and press Enter")
    notes = st.text_area("Notes", height=100)
    temperature = st.slider("temperature", 0.0, 2.0, 0.7, step=0.1)
    model = st.selectbox("model", ["gemma3:4b", "gemma3:1b", "qwen3.5:4b"])
    verbose = st.checkbox("verbose")
    uploaded = st.file_uploader("Upload a text file", type=["txt", "md"])

    if st.button("Show values"):
        st.write({"name": name, "notes_chars": len(notes), "temperature": temperature,
                  "model": model, "verbose": verbose,
                  "file": uploaded.name if uploaded else None})
    if uploaded is not None:
        st.text(uploaded.read().decode("utf-8")[:300])

# --- Layout --------------------------------------------------------------------------
with tab_layout:
    st.header("Layout")
    left, right = st.columns([2, 1])
    with left:
        st.info("st.columns([2, 1]) splits the width 2:1")
        with st.expander("st.expander hides details"):
            st.write("Hidden until clicked. Great for raw JSON or long sources.")
    with right:
        with st.container(border=True):
            st.write("st.container(border=True) groups elements")

    with st.status("A multi-step pipeline", expanded=True) as status:
        st.write("1. retrieve documents")
        st.write("2. build the prompt")
        st.write("3. call the model")
        status.update(label="Pipeline finished", state="complete")

    @st.dialog("A modal dialog")
    def show_dialog():
        st.write("Dialogs are functions decorated with st.dialog.")
        if st.button("Close"):
            st.rerun()

    if st.button("Open dialog"):
        show_dialog()

# --- Sidebar is always there ----------------------------------------------------------
with st.sidebar:
    st.header("Sidebar")
    st.write("Settings live here in our chat app.")
    st.radio("Appearance", ["system", "light", "dark"], horizontal=True)
