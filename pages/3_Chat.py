import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from agent import SimpleShipmentAgent

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

st.title("Agent Chat")

# Instantiate the agent once and store it in session state
if 'agent' not in st.session_state:
    if not GOOGLE_API_KEY:
        st.error("GOOGLE_API_KEY not found in environment variables. Please set it.")
        st.stop()
    st.session_state.agent = SimpleShipmentAgent(
        api_key=GOOGLE_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        model="gemini-2.5-flash"
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Type your message..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call agent to get response
    with st.spinner("Thinking..."):
        try:
            # Use the agent instance from session state
            response = asyncio.run(st.session_state.agent.run(prompt))
        except Exception as e:
            response = f"An unexpected error occurred: {e}"

    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(response)

    # Add assistant response to chat history
    st.session_state.messages.append(
        {"role": "assistant", "content": response})
