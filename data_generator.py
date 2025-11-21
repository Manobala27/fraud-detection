"""
Synthetic transaction data generator for fraud detection system.
Generates realistic normal and fraudulent transaction patterns.
"""
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from database import SessionLocal, Customer, Transaction, FraudLabel, init_db
import string

# Initialize database
init_db()

# Merchant categories
MERCHANTS = {
    'retail': ['Walmart', 'Target', 'Best Buy', 'Home Depot', 'Costco'],
    'food': ['McDonald\'s', 'Starbucks', 'Subway', 'Pizza Hut', 'KFC'],
    'gas': ['Shell', 'BP', 'Exxon', 'Chevron', '7-Eleven'],
    'online': ['Amazon', 'eBay', 'Netflix', 'Spotify', 'Uber'],
    'banking': ['ATM Withdrawal', 'Bank Transfer', 'Wire Transfer'],
    'suspicious': ['Unknown Merchant', 'Offshore Account', 'Cryptocurrency Exchange']
}

LOCATIONS = {
    'US': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia'],
    'International': ['London', 'Tokyo', 'Dubai', 'Singapore', 'Moscow', 'Beijing']
}

def generate_account_number():
    """Generate a random account number"""
    return ''.join(random.choices(string.digits, k=12))

def generate_customers(num_customers=100):
    """Generate synthetic customer profiles"""
    db = SessionLocal()
    customers = []
    
    first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'Robert', 'Jessica', 'William', 'Mary', 'James', 'Patricia', 'Richard', 'Jennifer', 'Joseph', 'Linda', 'Thomas', 'Elizabeth', 'Charles', 'Barbara']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Wilson', 'Moore', 'Taylor', 'Anderson', 'Thomas', 'Jackson', 'White', 'Harris', 'Martin', 'Thompson', 'Garcia', 'Martinez']
    
    used_emails = set()
    
    for i in range(num_customers):
        # Generate unique email
        attempts = 0
        while attempts < 100:
            first = random.choice(first_names)
            last = random.choice(last_names)
            email = f"{first.lower()}.{last.lower()}.{i}@email.com"
            if email not in used_emails:
                used_emails.add(email)
                break
            attempts += 1
        
        name = f"{first} {last}"
        account_number = generate_account_number()
        account_balance = round(random.uniform(1000, 50000), 2)
        account_type = random.choice(['checking', 'savings', 'credit'])
        
        customer = Customer(
            name=name,
            email=email,
            account_number=account_number,
            account_balance=account_balance,
            account_type=account_type,
            registration_date=datetime.utcnow() - timedelta(days=random.randint(30, 1000))
        )
        customers.append(customer)
        db.add(customer)
    
    db.commit()
    db.close()
    return customers

def generate_normal_transaction(customer, timestamp):
    """Generate a normal transaction"""
    transaction_types = ['deposit', 'withdrawal', 'transfer', 'purchase']
    transaction_type = random.choice(transaction_types)
    
    # Realistic amount ranges based on type
    if transaction_type == 'deposit':
        amount = round(random.uniform(100, 5000), 2)
        merchant = random.choice(MERCHANTS['banking'])
        location = random.choice(LOCATIONS['US'])
    elif transaction_type == 'withdrawal':
        amount = round(random.uniform(20, 500), 2)
        merchant = random.choice(MERCHANTS['banking'])
        location = random.choice(LOCATIONS['US'])
    elif transaction_type == 'transfer':
        amount = round(random.uniform(50, 2000), 2)
        merchant = 'Bank Transfer'
        location = random.choice(LOCATIONS['US'])
    else:  # purchase
        category = random.choice(['retail', 'food', 'gas', 'online'])
        merchant = random.choice(MERCHANTS[category])
        amount = round(random.uniform(10, 500), 2)
        location = random.choice(LOCATIONS['US'])
    
    # Generate IP and device (consistent for normal users)
    ip_address = f"{random.randint(192, 223)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
    device_id = f"device_{customer.id}_{random.randint(1000, 9999)}"
    
    return Transaction(
        customer_id=customer.id,
        transaction_type=transaction_type,
        amount=amount,
        merchant=merchant,
        location=location,
        timestamp=timestamp,
        ip_address=ip_address,
        device_id=device_id,
        is_fraud=False,
        risk_level='low'
    )

def generate_fraudulent_transaction(customer, timestamp):
    """Generate a fraudulent transaction with suspicious patterns"""
    # Fraud patterns: large amounts, unusual locations, suspicious merchants
    fraud_patterns = [
        'large_amount',
        'unusual_location',
        'suspicious_merchant',
        'rapid_transactions',
        'unusual_time'
    ]
    
    pattern = random.choice(fraud_patterns)
    
    if pattern == 'large_amount':
        amount = round(random.uniform(5000, 50000), 2)  # Unusually large
        merchant = random.choice(MERCHANTS['retail'] + MERCHANTS['online'])
        location = random.choice(LOCATIONS['US'])
    elif pattern == 'unusual_location':
        amount = round(random.uniform(100, 5000), 2)
        merchant = random.choice(MERCHANTS['retail'])
        location = random.choice(LOCATIONS['International'])  # Foreign location
    elif pattern == 'suspicious_merchant':
        amount = round(random.uniform(500, 10000), 2)
        merchant = random.choice(MERCHANTS['suspicious'])
        location = random.choice(LOCATIONS['International'])
    else:  # rapid_transactions or unusual_time
        amount = round(random.uniform(100, 2000), 2)
        merchant = random.choice(MERCHANTS['online'])
        location = random.choice(LOCATIONS['US'])
    
    # Suspicious IP and device (different from normal)
    ip_address = f"{random.randint(1, 191)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
    device_id = f"suspicious_device_{random.randint(10000, 99999)}"
    
    return Transaction(
        customer_id=customer.id,
        transaction_type=random.choice(['purchase', 'transfer', 'withdrawal']),
        amount=amount,
        merchant=merchant,
        location=location,
        timestamp=timestamp,
        ip_address=ip_address,
        device_id=device_id,
        is_fraud=True,
        risk_level='high'
    )

def generate_transactions(num_days=30, fraud_rate=0.05):
    """Generate transaction history for all customers"""
    db = SessionLocal()
    customers = db.query(Customer).all()
    
    if not customers:
        print("No customers found. Generating customers...")
        db.close()
        generate_customers(100)
        db = SessionLocal()
        customers = db.query(Customer).all()
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=num_days)
    
    transactions = []
    fraud_labels = []
    
    for customer in customers:
        # Generate transactions over the time period
        num_transactions = random.randint(5, 50)
        
        for _ in range(num_transactions):
            # Random timestamp within range
            time_offset = random.uniform(0, num_days * 24 * 60)  # minutes
            timestamp = start_date + timedelta(minutes=time_offset)
            
            # Determine if fraud (based on fraud_rate)
            is_fraud = random.random() < fraud_rate
            
            if is_fraud:
                transaction = generate_fraudulent_transaction(customer, timestamp)
            else:
                transaction = generate_normal_transaction(customer, timestamp)
            
            transactions.append(transaction)
            db.add(transaction)
            db.flush()  # Get transaction ID
            
            # Create fraud label for training
            label = FraudLabel(
                transaction_id=transaction.id,
                label=is_fraud,
                labeled_by='synthetic_generator'
            )
            fraud_labels.append(label)
            db.add(label)
    
    db.commit()
    
    # Count fraud before closing session
    fraud_count = sum(1 for t in transactions if t.is_fraud)
    total_count = len(transactions)
    
    db.close()
    
    print(f"Generated {total_count} transactions ({fraud_count} fraudulent)")
    return transactions

if __name__ == "__main__":
    print("Generating synthetic data...")
    db = SessionLocal()
    existing_customers = db.query(Customer).count()
    existing_transactions = db.query(Transaction).count()
    db.close()
    
    if existing_customers == 0:
        print("Generating customers...")
        generate_customers(100)
    else:
        print(f"Found {existing_customers} existing customers. Skipping customer generation.")
    
    if existing_transactions == 0:
        generate_transactions(num_days=30, fraud_rate=0.05)
    else:
        print(f"Found {existing_transactions} existing transactions. Skipping transaction generation.")
    
    print("Data generation complete!")

