import streamlit as st
import time
import httpx
from pipeline import ITInfraRAG
import os

st.set_page_config(
    page_title="IT Infrastructure Assistant",
    page_icon="🖥️",
    layout="wide"
)


st.markdown(
    """
    <style>

    .stApp {
        background-color: #0e1117;
        color: white;
    }

    .chat-user {
        background-color: #1f6feb;
        padding: 12px;
        border-radius: 12px;
        margin-bottom: 8px;
        width: fit-content;
        max-width: 70%;
        color: white;
    }

    .chat-bot {
        background-color: #161b22;
        padding: 12px;
        border-radius: 12px;
        margin-bottom: 8px;
        width: fit-content;
        max-width: 70%;
        border: 1px solid #30363d;
    }

    .title {
        font-size: 28px;
        font-weight: bold;
        margin-bottom: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


st.sidebar.title("⚙️ IT Infrastructure Assistant")

st.sidebar.markdown(
"""
Enterprise AI assistant for IT infrastructure.

Supported topics:

• Dell Servers  
• IBM Systems  
• Cisco Networking  
• Juniper Networking  
• Fortinet Firewalls  
• EUC Infrastructure
"""
)

if st.sidebar.button("Reset Chat"):
    st.session_state.messages = []


if "messages" not in st.session_state:
    st.session_state.messages = []


if "rag" not in st.session_state:

    client = httpx.Client(
        verify=False,
        timeout=60
    )

    rag = ITInfraRAG(
        pdf_folder="vendor_docs",
        api_key="your_api_key",
        http_client=client
    )

    rag.setup()

    st.session_state.rag = rag


st.markdown('<div class="title">🖥️ IT Infrastructure AI Assistant</div>', unsafe_allow_html=True)


for msg in st.session_state.messages:

    if msg["role"] == "user":

        st.markdown(
            f'<div class="chat-user">{msg["content"]}</div>',
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f'<div class="chat-bot">{msg["content"]}</div>',
            unsafe_allow_html=True
        )


query = st.chat_input(
    "Ask about servers, networking, firewall configuration..."
)


def typewriter(text):

    container = st.empty()

    output = ""

    for char in text:

        output += char

        container.markdown(
            f'<div class="chat-bot">{output}</div>',
            unsafe_allow_html=True
        )

        time.sleep(0.01)


if query:

    st.session_state.messages.append(
        {"role": "user", "content": query}
    )

    st.markdown(
        f'<div class="chat-user">{query}</div>',
        unsafe_allow_html=True
    )

    with st.spinner("Analyzing infrastructure documentation..."):

        try:

            response = st.session_state.rag.ask(query)
            # print(response)
        except Exception as e:

            error_text = str(e).lower()
            print(error_text)

            if "403" in error_text or "content blocked" in error_text:

                response = """
                            This query could not be processed due to the AI safety filter.

                            Please try rephrasing your question or ask another IT infrastructure related question.
                            """

            else:

                response = """
                            Something went wrong while processing your request.

                            Please try again in a moment.
                            """

    typewriter(response)

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )