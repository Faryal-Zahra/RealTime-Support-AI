from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
import sys
sys.path.append(os.path.dirname(__file__))

from chatbot import CustomerSupportChatbot

app = FastAPI(
    title="AI Customer Support Chatbot API",
    description="Powered by Google Gemini + LangChain + Pinecone",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global chatbot instance
chatbot_instance: Optional[CustomerSupportChatbot] = None


class InitRequest(BaseModel):
    google_api_key: str
    pinecone_api_key: str
    openweather_key: Optional[str] = ""
    alphavantage_key: Optional[str] = ""


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    response: str
    session_id: str


@app.post("/init")
async def initialize_chatbot(req: InitRequest):
    """Initialize the chatbot with API keys."""
    global chatbot_instance
    try:
        chatbot_instance = CustomerSupportChatbot(
            google_api_key=req.google_api_key,
            pinecone_api_key=req.pinecone_api_key,
            openweather_key=req.openweather_key,
            alphavantage_key=req.alphavantage_key
        )
        return {"status": "success", "message": "Chatbot initialized successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Send a message and get a response."""
    if chatbot_instance is None:
        raise HTTPException(
            status_code=400,
            detail="Chatbot not initialized. Call /init first."
        )
    try:
        response = chatbot_instance.chat(req.message)
        return ChatResponse(response=response, session_id=req.session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "chatbot_initialized": chatbot_instance is not None
    }


@app.delete("/chat/history")
async def clear_history():
    """Clear conversation history."""
    if chatbot_instance:
        chatbot_instance.memory.clear()
        return {"status": "success", "message": "Conversation history cleared."}
    raise HTTPException(status_code=400, detail="Chatbot not initialized.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
