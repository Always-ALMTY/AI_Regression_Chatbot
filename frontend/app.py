
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from llm.rag_pipeline import ask_regression_chatbot

# Page configuration
st.set_page_config(
    page_title="PCM Regression Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 PCM Regression Analysis Chatbot")

st.write(
    "Ask questions about PCM regression results, "
    "test failures, and test statistics."
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask your PCM regression question...")

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate chatbot response
    with st.chat_message("assistant"):

        with st.spinner("Analyzing regression data..."):

            answer = ask_regression_chatbot(question)

            st.markdown(answer)

    # Store chatbot response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
