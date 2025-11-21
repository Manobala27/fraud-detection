"""
Database models and initialization for the fraud detection system.
"""
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class Customer(Base):
    """Customer profile table"""
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    account_number = Column(String, unique=True, nullable=False)
    account_balance = Column(Float, default=0.0)
    account_type = Column(String, default='checking')  # checking, savings, credit
    registration_date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="customer")

class Transaction(Base):
    """Transaction history table"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)
    transaction_type = Column(String, nullable=False)  # deposit, withdrawal, transfer, purchase
    amount = Column(Float, nullable=False)
    merchant = Column(String, nullable=True)
    location = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    ip_address = Column(String, nullable=True)
    device_id = Column(String, nullable=True)
    
    # Fraud detection fields
    is_fraud = Column(Boolean, default=False)
    fraud_score = Column(Float, nullable=True)
    risk_level = Column(String, nullable=True)  # low, medium, high
    
    # Relationships
    customer = relationship("Customer", back_populates="transactions")

class FraudLabel(Base):
    """Fraud labels for training data"""
    __tablename__ = 'fraud_labels'
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey('transactions.id'), unique=True, nullable=False)
    label = Column(Boolean, nullable=False)  # True for fraud, False for normal
    labeled_by = Column(String, default='system')
    labeled_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    transaction = relationship("Transaction")

# Database setup
DATABASE_URL = "sqlite:///./fraud_detection.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    return engine

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

