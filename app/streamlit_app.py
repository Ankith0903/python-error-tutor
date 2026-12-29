"""Streamlit page: paste code and an error, then ask follow-up questions.

Run from the project folder:  streamlit run app\\streamlit_app.py
"""
import sys
from pathlib import Path

import streamlit as st

# Let this file import tutor.py, which sits in the same folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tutor import load_tutor, make_question  # noqa: E402


@st.cache_resource(show_spinner="Loading the model (first time only)...")
def get_tutor():
    return load_tutor()


def ask(messages):
    """Generate the model's reply to the conversation so far and add it."""
    tokenizer, model = get_tutor()
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True,
        return_tensors="pt", return_dict=True).to("cuda")
    output = model.generate(**inputs, max_new_tokens=300, do_sample=False)
    reply = tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    messages.append({"role": "assistant", "content": reply})


st.set_page_config(page_title="Python Error Tutor")
st.title("Python Error Tutor")
st.write("Paste your code and the error to start. Then ask follow-up questions below.")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.form("new_error"):
    code = st.text_area("Your code", height=150,
                        placeholder='names = ["Ana", "Ben"]\nprint(names[2])')
    traceback = st.text_area("The error (traceback)", height=150,
                             placeholder="Traceback (most recent call last): ...")
    started = st.form_submit_button("Explain the error (starts a new conversation)")

if started:
    if not code.strip() or not traceback.strip():
        st.warning("Paste both the code and the error.")
    else:
        st.session_state.messages = [{"role": "user", "content": make_question(code, traceback)}]
        with st.spinner("Thinking..."):
            ask(st.session_state.messages)

followup = st.chat_input("Ask a follow-up question")
if followup:
    if st.session_state.messages:
        st.session_state.messages.append({"role": "user", "content": followup})
        with st.spinner("Thinking..."):
            ask(st.session_state.messages)
    else:
        st.warning("Paste code and an error first.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.text(message["content"])
        else:
            st.markdown(message["content"].replace("\n", "  \n"))
