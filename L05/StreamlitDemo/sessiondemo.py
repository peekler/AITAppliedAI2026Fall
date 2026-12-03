

import time

import streamlit as st

st.title("State, caching, fragments")

# --- 1. The counter that resets ---------------------------------------------------
st.header("1. Why plain variables do not work")
st.code("""count = 0
if st.button("Increment (broken)"):
    count += 1
st.write(count)        # always 0 or 1: the script restarts on every click""")

count = 0
if st.button("Increment (broken)"):
    count += 1
st.write("broken counter:", count)

# --- 2. session_state survives reruns ---------------------------------------------
st.header("2. st.session_state")
if "count" not in st.session_state:          # init pattern: run once per session
    st.session_state.count = 0

if st.button("Increment (works)"):
    st.session_state.count += 1
st.write("session counter:", st.session_state.count)

st.caption("session_state is a dict that lives as long as this browser tab's session.")

# --- 3. Caching: do expensive setup once ------------------------------------------
st.header("3. Caching")


@st.cache_resource                     # for connections, clients, loaded models
def get_client():
    time.sleep(1.5)                    # pretend this is expensive
    return {"created_at": time.strftime("%H:%M:%S")}


@st.cache_data                         # for data derived from inputs (hashable args)
def expensive_sum(n: int) -> int:
    time.sleep(1.0)
    return sum(range(n))


client = get_client()
st.write("client created at", client["created_at"], "(same on every rerun)")
n = st.number_input("n", 1, 1_000_000, 100_000)
st.write("sum =", expensive_sum(n), "(cached per n)")

# --- 4. Fragments: rerun only a part of the page ------------------------------------
st.header("4. Fragments")


@st.fragment
def live_clock():
    st.write("fragment rerun at", time.strftime("%H:%M:%S"))
    st.button("Rerun only this fragment")


live_clock()
st.write("page rerun at", time.strftime("%H:%M:%S"))
st.caption("Click the fragment button: only the fragment's time changes.")
