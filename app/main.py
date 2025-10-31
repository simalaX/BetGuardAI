from fastapi import FastAPI
from app.routers import transactions
app = FastAPI(
    title="BetGuardAI Backend",
    description="AI powered fraud detection system for betting companies in kenya",
    version="1.0.0",

)

#Register routers
app.include_router(transactions.router)

@app.get("/")
def home():
    return{"message":"Welcome to BetGuardAI Backend"}
