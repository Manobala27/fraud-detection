"""
Feature engineering and data analytics for fraud detection.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from database import SessionLocal, Transaction, Customer, FraudLabel
from sqlalchemy import func

def load_transaction_data():
    """Load all transactions with customer and label data"""
    db = SessionLocal()
    
    query = db.query(
        Transaction.id,
        Transaction.customer_id,
        Transaction.transaction_type,
        Transaction.amount,
        Transaction.merchant,
        Transaction.location,
        Transaction.timestamp,
        Transaction.ip_address,
        Transaction.device_id,
        Transaction.is_fraud,
        Customer.account_balance,
        Customer.account_type,
        Customer.registration_date,
        FraudLabel.label
    ).join(
        Customer, Transaction.customer_id == Customer.id
    ).outerjoin(
        FraudLabel, Transaction.id == FraudLabel.transaction_id
    )
    
    df = pd.read_sql(query.statement, db.bind)
    db.close()
    
    return df

def engineer_features(df):
    """Create features for machine learning"""
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Time-based features
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['is_night'] = ((df['hour'] >= 22) | (df['hour'] <= 6)).astype(int)
    
    # Amount features
    df['amount_log'] = np.log1p(df['amount'])
    df['amount_zscore'] = (df['amount'] - df['amount'].mean()) / df['amount'].std()
    
    # Account features
    df['account_age_days'] = (df['timestamp'] - pd.to_datetime(df['registration_date'])).dt.days
    df['balance_ratio'] = df['amount'] / (df['account_balance'] + 1)
    
    # Location features
    df['is_international'] = df['location'].apply(
        lambda x: 1 if x in ['London', 'Tokyo', 'Dubai', 'Singapore', 'Moscow', 'Beijing'] else 0
    )
    
    # Merchant features
    suspicious_merchants = ['Unknown Merchant', 'Offshore Account', 'Cryptocurrency Exchange']
    df['is_suspicious_merchant'] = df['merchant'].apply(
        lambda x: 1 if x in suspicious_merchants else 0
    )
    
    # Transaction type encoding
    transaction_type_map = {'deposit': 0, 'withdrawal': 1, 'transfer': 2, 'purchase': 3}
    df['transaction_type_encoded'] = df['transaction_type'].map(transaction_type_map)
    
    # Account type encoding
    account_type_map = {'checking': 0, 'savings': 1, 'credit': 2}
    df['account_type_encoded'] = df['account_type'].map(account_type_map)
    
    # Customer transaction statistics (aggregated features)
    customer_stats = df.groupby('customer_id').agg({
        'amount': ['mean', 'std', 'count'],
        'timestamp': 'min'
    }).reset_index()
    customer_stats.columns = ['customer_id', 'avg_amount', 'std_amount', 'transaction_count', 'first_transaction']
    
    df = df.merge(customer_stats, on='customer_id', how='left')
    df['amount_vs_avg'] = df['amount'] / (df['avg_amount'] + 1)
    
    # Recent transaction count (last 24 hours)
    df['recent_transactions'] = 0
    for idx, row in df.iterrows():
        time_window = row['timestamp'] - timedelta(hours=24)
        recent_count = len(df[(df['customer_id'] == row['customer_id']) & 
                              (df['timestamp'] >= time_window) & 
                              (df['timestamp'] < row['timestamp'])])
        df.at[idx, 'recent_transactions'] = recent_count
    
    return df

def get_feature_columns():
    """Get list of feature columns for ML model"""
    return [
        'hour',
        'day_of_week',
        'is_weekend',
        'is_night',
        'amount_log',
        'amount_zscore',
        'account_age_days',
        'balance_ratio',
        'is_international',
        'is_suspicious_merchant',
        'transaction_type_encoded',
        'account_type_encoded',
        'amount_vs_avg',
        'recent_transactions',
        'transaction_count'
    ]

def detect_outliers(df, column='amount', method='iqr'):
    """Detect outliers using IQR or Z-score method"""
    if method == 'iqr':
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    else:  # z-score
        z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
        outliers = df[z_scores > 3]
    
    return outliers

def get_transaction_statistics(df):
    """Get statistical summary of transactions"""
    stats = {
        'total_transactions': len(df),
        'fraudulent_transactions': df['is_fraud'].sum() if 'is_fraud' in df.columns else 0,
        'fraud_rate': df['is_fraud'].mean() if 'is_fraud' in df.columns else 0,
        'avg_amount': df['amount'].mean(),
        'median_amount': df['amount'].median(),
        'max_amount': df['amount'].max(),
        'min_amount': df['amount'].min(),
        'total_volume': df['amount'].sum(),
        'unique_customers': df['customer_id'].nunique(),
        'unique_merchants': df['merchant'].nunique(),
    }
    return stats

