from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv

# Import our custom modules
from database import get_db_pool
from ai_brain import generate_ai_reply
from payment_guard import process_incoming_sms

load_dotenv()

app = FastAPI(title="T-BAG Assistant API", version="1.0.0")

# Allow the Website Widget and Manager Dashboards to talk to this server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, lock this to your actual domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- MODELS ---
class ChatRequest(BaseModel):
    business_slug: str
    customer_phone: str
    message: str

class SMSWebhook(BaseModel):
    sender: str
    message: str

# --- STARTUP EVENT ---
@app.on_event("startup")
async def startup():
    # Initialize Database connection pool
    await get_db_pool()
    print("T-BAG System is Online. Ready to serve millions of Assistants.")

# --- ENDPOINTS ---

@app.get("/")
def health_check():
    return {"status": "active", "system": "T-BAG AI", "message": "Server is running"}

@app.post("/api/chat")
async def handle_chat(request: ChatRequest):
    """
    This is the core endpoint. Website widget, WhatsApp, and Instagram 
    all send messages here. The AI figures out which business it is.
    """
    # 1. Look up business by slug (e.g., 'zuri')
    # 2. Fetch products for that business
    # 3. Send message + context to AI
    # 4. Return AI reply + product cards
    
    ai_response = await generate_ai_reply(request.business_slug, request.message)
    return ai_response

@app.post("/api/payment-guard/sms")
async def handle_sms(request: SMSWebhook):
    """
    The Android SMS Forwarder app sends the MoMo SMS here.
    """
    result = await process_incoming_sms(request.sender, request.message)
    return result

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
