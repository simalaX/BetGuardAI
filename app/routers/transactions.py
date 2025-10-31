from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.fraud_detector import FraudDetector

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# Initialize a detector instance
detector = FraudDetector()

# Request Models
class TrainRequest(BaseModel):
    amounts: list[float]

class CheckRequest(BaseModel):
    amount: float

@router.get("/")
def get_transactions():
    """Basic health check endpoint for transactions."""
    return {"message": "Transaction endpoint ready"}

@router.post("/train")
def train_model(request: TrainRequest):
    """
    Train model using historical transaction amounts.
    Example input: {"amounts": [100, 120, 130, 90, 110]}
    """
    try:
        detector.train(request.amounts)
        return {"message": "Model trained successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/check")
def check_transaction(request: CheckRequest):
    """
    Check a single transaction amount for fraud.
    Example input: {"amount": 500}
    """
    try:
        result = detector.predict(request.amount)
        result["details"] = {
            "ml_score": result["risk_score"],
            "time_risk": 0.3,
            "velocity_risk": 0.0
        }
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))