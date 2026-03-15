"""
Home page for Streamlit app entry.
"""

from uuid import uuid4

import streamlit as st

# Hide sidebar for cleaner look
hide_sidebar_style = """
    <style>
        [data-testid="stSidebarNav"] {
            display: none;
        }
    </style>
"""
st.markdown(hide_sidebar_style, unsafe_allow_html=True)

st.set_page_config(page_title="LangGraph Chat")
st.title("Welcome to LangGraph Assistant")

# Initialize a local session id so we do not depend on external auth services.
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid4())

username = st.text_input("Name (optional)", placeholder="Enter your name")

if st.button("Continue to Chat", type="primary"):
    st.session_state["username"] = username.strip() or "Guest"
    st.switch_page("pages/chat.py")
