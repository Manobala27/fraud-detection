"""
FastAPI backend for real-time transaction processing and fraud detection.
"""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import pandas as pd

from database import get_db, Transaction, Customer, init_db
from ml_model import FraudDetectionModel
import json

# Initialize database
init_db()

# Initialize FastAPI app
app = FastAPI(title="Fraud Detection API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML model
fraud_model = FraudDetectionModel()
try:
    fraud_model.load()
except:
    print("Model not found. Please train the model first.")

# Pydantic models
class TransactionRequest(BaseModel):
    customer_id: int
    transaction_type: str = Field(..., description="Type: deposit, withdrawal, transfer, purchase")
    amount: float = Field(..., gt=0, description="Transaction amount")
    merchant: Optional[str] = None
    location: Optional[str] = None
    ip_address: Optional[str] = None
    device_id: Optional[str] = None

class TransactionResponse(BaseModel):
    transaction_id: int
    customer_id: int
    amount: float
    fraud_score: float
    risk_level: str
    is_fraud: bool
    timestamp: datetime

class Alert(BaseModel):
    transaction_id: int
    customer_id: int
    amount: float
    fraud_score: float
    risk_level: str
    timestamp: datetime
    message: str

# In-memory alert storage (in production, use Redis or database)
alerts_queue = []

def check_fraud_and_alert(transaction: Transaction, fraud_result: dict, db: Session):
    """Check fraud and create alert if suspicious"""
    if fraud_result['risk_level'] in ['high', 'medium']:
        alert = Alert(
            transaction_id=transaction.id,
            customer_id=transaction.customer_id,
            amount=transaction.amount,
            fraud_score=fraud_result['fraud_score'],
            risk_level=fraud_result['risk_level'],
            timestamp=transaction.timestamp,
            message=f"Suspicious transaction detected: {transaction.transaction_type} of ${transaction.amount:.2f} with {fraud_result['fraud_score']:.2%} fraud probability"
        )
        alerts_queue.append(alert.dict())
        print(f"🚨 ALERT: {alert.message}")

@app.post("/transactions", response_model=TransactionResponse)
async def create_transaction(
    transaction_data: TransactionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Process a new transaction and perform real-time fraud detection"""
    
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == transaction_data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Create transaction record
    transaction = Transaction(
        customer_id=transaction_data.customer_id,
        transaction_type=transaction_data.transaction_type,
        amount=transaction_data.amount,
        merchant=transaction_data.merchant,
        location=transaction_data.location or "Unknown",
        ip_address=transaction_data.ip_address,
        device_id=transaction_data.device_id,
        timestamp=datetime.utcnow()
    )
    
    db.add(transaction)
    db.flush()  # Get transaction ID
    
    # Prepare data for ML model
    transaction_df = pd.DataFrame([{
        'id': transaction.id,
        'customer_id': transaction.customer_id,
        'transaction_type': transaction.transaction_type,
        'amount': transaction.amount,
        'merchant': transaction.merchant or 'Unknown',
        'location': transaction.location or 'Unknown',
        'timestamp': transaction.timestamp,
        'ip_address': transaction.ip_address or '0.0.0.0',
        'device_id': transaction.device_id or 'unknown',
        'is_fraud': False,
        'account_balance': customer.account_balance,
        'account_type': customer.account_type,
        'registration_date': customer.registration_date
    }])
    
    # Real-time fraud detection
    try:
        fraud_result = fraud_model.predict(transaction_df)
        
        # Update transaction with fraud detection results
        transaction.is_fraud = fraud_result['is_fraud']
        transaction.fraud_score = fraud_result['fraud_score']
        transaction.risk_level = fraud_result['risk_level']
        
        # Check and alert if suspicious
        background_tasks.add_task(check_fraud_and_alert, transaction, fraud_result, db)
        
    except Exception as e:
        print(f"Error in fraud detection: {e}")
        fraud_result = {
            'is_fraud': False,
            'fraud_score': 0.0,
            'risk_level': 'low'
        }
    
    db.commit()
    
    return TransactionResponse(
        transaction_id=transaction.id,
        customer_id=transaction.customer_id,
        amount=transaction.amount,
        fraud_score=fraud_result['fraud_score'],
        risk_level=fraud_result['risk_level'],
        is_fraud=fraud_result['is_fraud'],
        timestamp=transaction.timestamp
    )

@app.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    customer_id: Optional[int] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get transaction history"""
    query = db.query(Transaction)
    
    if customer_id:
        query = query.filter(Transaction.customer_id == customer_id)
    
    transactions = query.order_by(Transaction.timestamp.desc()).limit(limit).all()
    
    return [
        TransactionResponse(
            transaction_id=t.id,
            customer_id=t.customer_id,
            amount=t.amount,
            fraud_score=t.fraud_score or 0.0,
            risk_level=t.risk_level or 'low',
            is_fraud=t.is_fraud,
            timestamp=t.timestamp
        )
        for t in transactions
    ]

@app.get("/alerts", response_model=List[Alert])
async def get_alerts(limit: int = 50):
    """Get recent fraud alerts"""
    return alerts_queue[-limit:]

@app.get("/customers")
async def get_customers(db: Session = Depends(get_db)):
    """Get all customers"""
    customers = db.query(Customer).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "account_number": c.account_number,
            "account_balance": c.account_balance,
            "account_type": c.account_type
        }
        for c in customers
    ]

@app.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get system statistics"""
    total_transactions = db.query(Transaction).count()
    fraudulent_transactions = db.query(Transaction).filter(Transaction.is_fraud == True).count()
    total_customers = db.query(Customer).count()
    
    total_amount = db.query(Transaction).with_entities(
        db.func.sum(Transaction.amount)
    ).scalar() or 0
    
    return {
        "total_transactions": total_transactions,
        "fraudulent_transactions": fraudulent_transactions,
        "fraud_rate": fraudulent_transactions / total_transactions if total_transactions > 0 else 0,
        "total_customers": total_customers,
        "total_volume": float(total_amount),
        "active_alerts": len(alerts_queue)
    }

@app.post("/model/retrain")
async def retrain_model():
    """Retrain the fraud detection model"""
    try:
        fraud_model.train()
        return {"message": "Model retrained successfully", "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retraining model: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": fraud_model.is_trained,
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

