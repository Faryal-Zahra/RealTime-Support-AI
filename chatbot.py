import os
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from pinecone import Pinecone, ServerlessSpec
from tools import get_weather, get_stock_price
from faq_loader import load_faqs_to_pinecone
import re


class CustomerSupportChatbot:
    def __init__(self, google_api_key, pinecone_api_key, openweather_key="", alphavantage_key=""):
        self.google_api_key = google_api_key
        self.openweather_key = openweather_key
        self.alphavantage_key = alphavantage_key

        os.environ["GOOGLE_API_KEY"] = google_api_key
        os.environ["PINECONE_API_KEY"] = pinecone_api_key

        # LLM - Google Gemini via AI Studio
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=google_api_key,
            temperature=0.3,
            convert_system_message_to_human=True
        )

        # Embeddings
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=google_api_key
        )

        # Pinecone setup
        self.pc = Pinecone(api_key=pinecone_api_key)
        self.index_name = "customer-support-faq"
        self._setup_pinecone()

        # Vector store
        self.vectorstore = PineconeVectorStore(
            index_name=self.index_name,
            embedding=self.embeddings
        )

        # Conversation memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )

        # QA Chain
        self.qa_chain = self._build_chain()

    def _setup_pinecone(self):
        existing = [i.name for i in self.pc.list_indexes()]
        if self.index_name not in existing:
            self.pc.create_index(
                name=self.index_name,
                dimension=768,
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region="us-east-1")
            )
            # Load FAQ data into Pinecone
            load_faqs_to_pinecone(self.pc, self.index_name, self.embeddings)

    def _build_chain(self):
        prompt_template = """You are a helpful AI customer support agent. 
Use the provided context from our FAQ database to answer questions accurately.
Be friendly, concise, and professional.

Context from FAQ:
{context}

Chat History:
{chat_history}

Customer Question: {question}

Helpful Answer:"""

        prompt = PromptTemplate(
            input_variables=["context", "chat_history", "question"],
            template=prompt_template
        )

        return ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3}),
            memory=self.memory,
            combine_docs_chain_kwargs={"prompt": prompt},
            return_source_documents=False,
            verbose=False
        )

    def _detect_intent(self, message: str):
        """Detect if user is asking for weather or stock data."""
        msg = message.lower()

        # Weather intent
        weather_match = re.search(
            r"weather\s+(?:in|for|at)?\s*([a-zA-Z\s]+)", msg
        )
        if "weather" in msg and weather_match:
            city = weather_match.group(1).strip()
            return "weather", city

        # Stock intent
        stock_match = re.search(
            r"stock\s+(?:price\s+)?(?:of|for)?\s*([A-Z]{1,5})", message, re.IGNORECASE
        )
        if ("stock" in msg or "price" in msg or "share" in msg) and stock_match:
            symbol = stock_match.group(1).upper()
            return "stock", symbol

        return None, None

    def chat(self, user_message: str) -> str:
        # Check for real-time data intents first
        intent, param = self._detect_intent(user_message)

        if intent == "weather":
            if self.openweather_key:
                weather_data = get_weather(param, self.openweather_key)
                context_msg = f"{user_message}\n\nReal-time weather data retrieved: {weather_data}"
                response = self.llm.invoke(
                    f"The customer asked about weather. Here is the current data: {weather_data}\n"
                    f"Please format this nicely and answer: {user_message}"
                )
                return response.content
            else:
                return f"⚠️ Weather lookup requires an OpenWeather API key. Please add it in the sidebar.\n\nI can still help with other questions!"

        if intent == "stock":
            if self.alphavantage_key:
                stock_data = get_stock_price(param, self.alphavantage_key)
                response = self.llm.invoke(
                    f"The customer asked about stock price. Here is the current data: {stock_data}\n"
                    f"Please format this nicely and answer: {user_message}"
                )
                return response.content
            else:
                return f"⚠️ Stock price lookup requires an Alpha Vantage API key. Please add it in the sidebar.\n\nI can still help with other questions!"

        # Default: FAQ + memory chain
        try:
            result = self.qa_chain({"question": user_message})
            return result["answer"]
        except Exception as e:
            return f"I'm sorry, I encountered an error: {str(e)}. Please try again."
