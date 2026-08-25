import numpy as np
from sklearn.ensemble import IsolationForest
import joblib

class AnomalyModel:
    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=42
        )

    def train(self, X):
        self.model.fit(X)

    def predict(self, X):
        preds = self.model.predict(X)
        scores = self.model.decision_function(X)

        return [
            {
                "is_anomaly": pred == -1,
                "score": float(score)
            }
            for pred, score in zip(preds, scores)
        ]

    def save(self, path="model.pkl"):
        joblib.dump(self.model, path)

    def load(self, path="model.pkl"):
        self.model = joblib.load(path)