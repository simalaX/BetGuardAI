from fastapi import FastAPI
from app.routers import transactions
from datetime import datetime

# --- FastAPI App Configuration ---
app = FastAPI(
    title="BetGuardAI Backend",
    description="AI-powered fraud detection system for betting companies in Kenya",
    version="1.0.0",
)

# --- Register Routers ---
app.include_router(transactions.router)

# --- Root Endpoint ---
@app.get("/")
def home():
    """
    Health check / root endpoint for the API.
    Returns API status and current server time.
    """
    return {
        "message": "Welcome to BetGuardAI Backend 🚀",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat()
    }