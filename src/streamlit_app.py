import streamlit as st
import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Ensure we can import from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.processor import QueryProcessor

st.set_page_config(page_title="Crypto Agent", page_icon="🪙")

st.title("🪙 Crypto Agent")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Check for API Key in env
env_api_key = os.getenv("HUGGINGFACE_API_KEY") or os.getenv("HF_TOKEN")

# Sidebar
with st.sidebar:
    st.header("Settings")
    
    # API Key Input
    user_api_key = st.text_input("HuggingFace API Key", type="password", value=env_api_key if env_api_key else "")
    
    if user_api_key:
        os.environ["HUGGINGFACE_API_KEY"] = user_api_key 

    st.markdown("---")
    st.header("Controls")
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("**Status**")
    if user_api_key:
        st.success("LLM Connected")
    else:
        st.error("LLM Disconnected: Please enter your API Key.")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "processor" not in st.session_state or ("user_api_key" in st.session_state and st.session_state.user_api_key != user_api_key):
    # Re-initialize if key changes or not set
    if user_api_key:
        st.session_state.processor = QueryProcessor(kb_path="data/kb.json", api_key=user_api_key)
        st.session_state.user_api_key = user_api_key
    else:
         st.session_state.processor = None

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask about a cryptocurrency (e.g., 'Price of BTC?')..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Processing..."):
            if st.session_state.processor is None:
                st.error("Please enter a valid HuggingFace API Key in the sidebar to proceed.")
                st.session_state.messages.append({"role": "assistant", "content": "Please enter a valid HuggingFace API Key in the sidebar to proceed."})
            else:
                try:
                    response, confidence = st.session_state.processor.process_query(prompt)
                    st.markdown(response)
                    st.caption(f"Confidence: {confidence}")
                    
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    st.error(f"An error occurred: {e}")
