import streamlit as st

st.title("Hello, Applied AI - PETER's site - DDDDDD")
st.write("This page belongs to PETER. Move the slider and watch it rerun.")

n = st.slider("How many tokens per second?", min_value=1, max_value=100, value=30)
seconds = 200 / n
st.write(f"A 200-token answer takes about **{seconds:.1f} s** at {n} tokens/s.")

if n < 10:
    st.warning("Below 10 tokens/s a chat feels sluggish.")
elif n >= 30:
    st.success("Comfortable for chat.")

st.caption("Tip: edit this file and save; Streamlit offers to rerun automatically.")
