import os
from app.ai.model import AnomalyModel

def test_model():
    # 🔥 get project root
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

    print("Loading model from:", MODEL_PATH)

    model = AnomalyModel()
    model.load(MODEL_PATH)

    print("Normal:", model.predict([[50, 1]]))
    print("Borderline:", model.predict([[300, 1]]))
    print("Anomaly:", model.predict([[1200, 1]]))


if __name__ == "__main__":
    test_model()