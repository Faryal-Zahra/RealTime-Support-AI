# 🤖 AI Customer Support Chatbot

A production-ready AI chatbot powered by **Google Gemini** (via AI Studio), **LangChain**, and **Pinecone** vector database.

## ✨ Features

- 🧠 **FAQ Answering** — Uses LLM + Pinecone vector search to answer customer questions
- 🌤️ **Real-Time Weather** — Fetches live weather data via OpenWeatherMap API
- 📈 **Stock Prices** — Retrieves live stock prices via Alpha Vantage API
- 💬 **Conversation Memory** — Remembers chat context using LangChain memory
- 🖥️ **Dual Deployment** — Streamlit UI or FastAPI REST backend

---

## 🗂️ Project Structure

```
ai_chatbot/
├── app/
│   ├── streamlit_app.py    # Streamlit frontend
│   ├── fastapi_app.py      # FastAPI REST backend
│   ├── chatbot.py          # Core chatbot logic
│   ├── tools.py            # Weather & stock API tools
│   └── faq_loader.py       # FAQ data + Pinecone loader
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
cd ai_chatbot
pip install -r requirements.txt
```

### 2. Set Up API Keys

```bash
cp .env.example .env
# Edit .env with your API keys
```

**Required:**
- **Google AI Studio** → https://aistudio.google.com/app/apikey
- **Pinecone** → https://www.pinecone.io/ (Free tier works!)

**Optional (for real-time data):**
- **OpenWeatherMap** → https://openweathermap.org/api (Free tier)
- **Alpha Vantage** → https://www.alphavantage.co/support/#api-key (Free tier)

### 3. Run with Streamlit (Recommended)

```bash
cd app
streamlit run streamlit_app.py
```

Open http://localhost:8501 in your browser.

### 4. Run with FastAPI (Alternative)

```bash
cd app
uvicorn fastapi_app:app --reload --port 8000
```

API docs available at http://localhost:8000/docs

---

## 🔌 FastAPI Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/init` | Initialize chatbot with API keys |
| POST | `/chat` | Send a message, get a response |
| GET | `/health` | Health check |
| DELETE | `/chat/history` | Clear conversation history |

### Example API Usage

```bash
# Initialize
curl -X POST http://localhost:8000/init \
  -H "Content-Type: application/json" \
  -d '{"google_api_key": "YOUR_KEY", "pinecone_api_key": "YOUR_KEY"}'

# Chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is your return policy?"}'
```

---

## 💬 Example Queries

| Type | Example |
|------|---------|
| FAQ | *"What is your return policy?"* |
| FAQ | *"How do I track my order?"* |
| FAQ | *"What payment methods do you accept?"* |
| Weather | *"What's the weather in Lahore?"* |
| Weather | *"Weather in New York"* |
| Stock | *"What's the stock price of AAPL?"* |
| Stock | *"TSLA stock price"* |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| LLM | Google Gemini 1.5 Flash (AI Studio) |
| Embeddings | Google `embedding-001` |
| Vector DB | Pinecone (Serverless) |
| Framework | LangChain |
| Memory | ConversationBufferMemory |
| UI | Streamlit |
| API | FastAPI |
| Real-time Data | OpenWeatherMap + Alpha Vantage |

---

## 📦 Customizing FAQs

Edit `app/faq_loader.py` to add your own company FAQs:

```python
FAQS = [
    {
        "question": "Your custom question?",
        "answer": "Your custom answer."
    },
    # Add more...
]
```

After editing, delete the Pinecone index and restart to reload.

---

## 📄 License

MIT License — Free to use and modify.
