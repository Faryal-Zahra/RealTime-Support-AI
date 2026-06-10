import streamlit as st
import os
from chatbot import CustomerSupportChatbot

st.set_page_config(
    page_title="AI Customer Support",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Customer Support Chatbot")
st.markdown("Powered by **Google Gemini** + **LangChain** + **Pinecone**")

# Sidebar config
with st.sidebar:
    st.header("⚙️ Configuration")
    google_api_key = st.text_input("Google AI Studio API Key", type="password",
                                    value=os.getenv("GOOGLE_API_KEY", ""))
    pinecone_api_key = st.text_input("Pinecone API Key", type="password",
                                      value=os.getenv("PINECONE_API_KEY", ""))
    openweather_key = st.text_input("OpenWeather API Key (optional)", type="password",
                                     value=os.getenv("OPENWEATHER_API_KEY", ""))
    alphavantage_key = st.text_input("Alpha Vantage API Key (optional)", type="password",
                                      value=os.getenv("ALPHAVANTAGE_API_KEY", ""))

    st.divider()
    if st.button("🔄 Clear Chat History"):
        st.session_state.messages = []
        st.session_state.chatbot = None
        st.rerun()

    st.markdown("### 💡 Try asking:")
    st.markdown("""
    - *What is your return policy?*
    - *What's the weather in Lahore?*
    - *What's the stock price of AAPL?*
    - *How do I track my order?*
    - *What payment methods do you accept?*
    """)

# Init chatbot
if "chatbot" not in st.session_state:
    st.session_state.chatbot = None
if "messages" not in st.session_state:
    st.session_state.messages = []

if google_api_key and pinecone_api_key:
    if st.session_state.chatbot is None:
        with st.spinner("Initializing chatbot..."):
            try:
                st.session_state.chatbot = CustomerSupportChatbot(
                    google_api_key=google_api_key,
                    pinecone_api_key=pinecone_api_key,
                    openweather_key=openweather_key,
                    alphavantage_key=alphavantage_key
                )
                st.success("✅ Chatbot ready!")
            except Exception as e:
                st.error(f"Error initializing chatbot: {e}")
else:
    st.warning("⚠️ Please enter your API keys in the sidebar to get started.")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything..."):
    if st.session_state.chatbot is None:
        st.error("Please configure your API keys first.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.chatbot.chat(prompt)
            st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})
