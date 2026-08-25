from sklearn.ensemble import IsolationForest
import numpy as np

class AIAnomalyDetector:
    def __init__(self):
        X = np.array([[i, i % 50] for i in range(1, 500)])
        self.model = IsolationForest(contamination=0.05)
        self.model.fit(X)

    def is_anomalous(self, tx):
        features = np.array([[tx.amount, tx.timestamp % 100]])
        return self.model.predict(features)[0] == -1