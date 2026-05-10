import os
import pickle
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

def train_model():
    np.random.seed(42)
    n_samples = 1000
    amount = np.random.lognormal(mean=10, sigma=1, size=n_samples)
    hour = np.random.randint(0, 24, size=n_samples)
    day_of_week = np.random.randint(0, 7, size=n_samples)
    transactions_last_hour = np.random.poisson(lam=1, size=n_samples)
    country_mismatch = np.random.choice([0, 1], size=n_samples, p=[0.95, 0.05])
    is_new_device = np.random.choice([0, 1], size=n_samples, p=[0.9, 0.1])
    
    X = np.column_stack([amount, hour, day_of_week, transactions_last_hour, country_mismatch, is_new_device])
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(X_scaled)
    
    model_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(model_dir, "model.pkl")
    scaler_path = os.path.join(model_dir, "scaler.pkl")
    
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    with open(scaler_path, "wb") as f:
        pickle.dump(scaler, f)
    
    print(f"Model trained and saved to {model_path}")

if __name__ == "__main__":
    train_model()
