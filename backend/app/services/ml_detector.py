import os
import pickle
import numpy as np
from app.ml.train import train_model

model = None
scaler = None

def load_or_train_model():
    global model, scaler
    # Get correct paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_dir = os.path.join(current_dir, "..", "ml")
    model_path = os.path.join(model_dir, "model.pkl")
    scaler_path = os.path.join(model_dir, "scaler.pkl")
    
    # Ensure model directory exists
    os.makedirs(model_dir, exist_ok=True)
    
    if not os.path.exists(model_path) or not os.path.exists(scaler_path):
        print("Training ML model...")
        train_model()
    
    print("Loading ML model...")
    with open(model_path, "rb") as f:
        model = pickle.load(f)
    with open(scaler_path, "rb") as f:
        scaler = pickle.load(f)
    print("ML model loaded!")

async def get_anomaly_score(transaction: dict) -> float:
    global model, scaler
    if model is None or scaler is None:
        load_or_train_model()
    
    features = np.array([
        transaction["amount"],
        transaction.get("hour_of_day", 12),
        transaction.get("day_of_week", 3),
        transaction.get("transactions_last_hour", 1),
        transaction.get("country_mismatch", 0),
        transaction.get("is_new_device", 0)
    ]).reshape(1, -1)
    
    features_scaled = scaler.transform(features)
    decision_score = model.decision_function(features_scaled)[0]
    anomaly_score = 1 - (decision_score + 0.5) / 1.0
    anomaly_score = max(0.0, min(1.0, anomaly_score))
    return anomaly_score
