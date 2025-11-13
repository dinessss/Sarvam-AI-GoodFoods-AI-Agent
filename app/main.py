import streamlit as st
import sys
import json
from pathlib import Path

# Add parent directory for module import
sys.path.insert(0, str(Path(__file__).parent.parent))
from agent.agent import handle_user_message

st.set_page_config(page_title="GoodFoods AI Assistant", page_icon="🤖", layout="centered")
st.title("🤖 GoodFoods AI Assistant")
st.write("Welcome! I can help you find and book a table at any GoodFoods branch across the city.")

# --- Load branches data ---
with open(Path(__file__).parent.parent / "data" / "branches.json") as f:
    branches = json.load(f)

# --- Maintain chat history ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Handle new message ---
if prompt := st.chat_input("Type your message here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    response = handle_user_message(prompt, branches)

    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)
