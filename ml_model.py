"""
Machine Learning model for fraud detection.
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
import joblib
import os
from feature_engineering import load_transaction_data, engineer_features, get_feature_columns

MODEL_PATH = 'fraud_detection_model.pkl'
SCALER_PATH = 'feature_scaler.pkl'

class FraudDetectionModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = get_feature_columns()
        self.is_trained = False
    
    def train(self, test_size=0.2, random_state=42):
        """Train the fraud detection model"""
        print("Loading transaction data...")
        df = load_transaction_data()
        
        print("Engineering features...")
        df = engineer_features(df)
        
        # Use fraud label if available, otherwise use is_fraud
        if 'label' in df.columns:
            df['target'] = df['label'].fillna(df['is_fraud']).astype(int)
        else:
            df['target'] = df['is_fraud'].astype(int)
        
        # Select features
        X = df[self.feature_columns].fillna(0)
        y = df['target']
        
        # Handle class imbalance with class weights
        print(f"Class distribution: {y.value_counts().to_dict()}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest with class weights
        print("Training Random Forest model...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight='balanced',
            random_state=random_state,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        
        print("\n" + "="*50)
        print("Model Evaluation Metrics")
        print("="*50)
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, y_pred))
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Most Important Features:")
        print(feature_importance.head(10))
        
        self.is_trained = True
        
        # Save model
        self.save()
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'feature_importance': feature_importance.to_dict('records')
        }
    
    def predict(self, transaction_data):
        """Predict fraud probability for a single transaction"""
        if not self.is_trained:
            self.load()
        
        if self.model is None:
            raise ValueError("Model not trained. Please train the model first.")
        
        # Convert to DataFrame if needed
        if isinstance(transaction_data, dict):
            df = pd.DataFrame([transaction_data])
        else:
            df = transaction_data.copy()
        
        # Engineer features
        df = engineer_features(df)
        
        # Select features
        X = df[self.feature_columns].fillna(0)
        
        # Scale
        X_scaled = self.scaler.transform(X)
        
        # Predict
        fraud_probability = self.model.predict_proba(X_scaled)[0, 1]
        fraud_prediction = self.model.predict(X_scaled)[0]
        
        return {
            'is_fraud': bool(fraud_prediction),
            'fraud_score': float(fraud_probability),
            'risk_level': self._get_risk_level(fraud_probability)
        }
    
    def _get_risk_level(self, fraud_score):
        """Convert fraud score to risk level"""
        if fraud_score >= 0.7:
            return 'high'
        elif fraud_score >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def save(self):
        """Save model and scaler to disk"""
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.scaler, SCALER_PATH)
        print(f"Model saved to {MODEL_PATH}")
        print(f"Scaler saved to {SCALER_PATH}")
    
    def load(self):
        """Load model and scaler from disk"""
        if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
            self.model = joblib.load(MODEL_PATH)
            self.scaler = joblib.load(SCALER_PATH)
            self.is_trained = True
            print("Model loaded successfully")
        else:
            print("Model files not found. Please train the model first.")

if __name__ == "__main__":
    # Train the model
    model = FraudDetectionModel()
    results = model.train()
    print("\nTraining complete!")

