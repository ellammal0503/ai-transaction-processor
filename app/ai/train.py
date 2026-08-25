# app/ai/train.py

import random
import numpy as np
from app.ai.model import AnomalyModel
import joblib


def generate_data(n=1000):
    X = []

    for _ in range(n):
        r = random.random()

        # 🟢 Normal transactions (90%)
        if r < 0.9:
            amount = random.uniform(10, 200)

        # 🟡 Slightly unusual (8%)
        elif r < 0.98:
            amount = random.uniform(200, 500)

        # 🔴 Rare anomalies (2%)
        else:
            amount = random.uniform(500, 2000)

        currency = random.choice([1, 2, 3])  # encoded USD, INR, EUR

        X.append([amount, currency])

    return np.array(X)


if __name__ == "__main__":
    print("🔄 Generating training data...")
    X = generate_data(2000)

    model = AnomalyModel()
    model.train(X)

    model.save("model.pkl")

    print("✅ Model trained and saved as model.pkl")