# 🚀 AI Transaction Processing System

> Built as part of AI/ML + Backend Engineering portfolio project

An async, scalable transaction processing system with **ML-based anomaly detection** using Isolation Forest.

---

## 🧠 Features

- Stream-based transaction ingestion
- Input validation & normalization
- Deduplication layer
- Async worker pool (concurrent processing)
- Retry with exponential backoff
- External service simulation
- 🤖 AI Anomaly Detection (IsolationForest)
- Structured error handling
- Metrics collection
- FastAPI REST APIs

---

flowchart TD

    A[Input Stream / API Request] --> B[Validation Layer]
    B --> C[Deduplication Layer]
    C --> D[Async Queue]

    D --> E1[Worker Pool - Worker 1]
    D --> E2[Worker Pool - Worker 2]
    D --> E3[Worker Pool - Worker N]

    E1 --> F[External Service Simulation]
    E2 --> F
    E3 --> F

    F --> G[AI Anomaly Detection<br/>Isolation Forest Model]

    G --> H[Decision Engine]

    H -->|Normal Transaction| I[Success Result]
    H -->|Anomaly Detected| J[Rejected / Failure Result]

    I --> K[Metrics Collector]
    J --> K

    K --> L[Job Status API / Response Layer]

    L --> M[Client / Dashboard / Swagger UI]
    
## 🏗 Architecture
Input Stream
↓
Validation
↓
Deduplication
↓
Queue
↓
Worker Pool
↓
External Service
↓
AI Decision Layer
↓
Result Store + Metrics


---

## 🤖 AI Integration

This system uses **Isolation Forest (unsupervised ML)** for anomaly detection.

### Features used:
- Transaction amount
- Currency encoding

### Output:
- `is_anomaly`: True / False
- `score`: anomaly score

Transactions flagged as anomalies are **rejected before processing**.

---

## ⚙️ Setup

### 1. Create virtual environment

```bash
python -m venv .venv
source .venv/bin/activate

2. Install dependencies
pip install -r requirements.txt

This generates:
model.pkl

🔍 Test ML Model
python tests/test_model.py

🚀 Run API Server
uvicorn app.api:app --reload
Open Swagger UI:
http://127.0.0.1:8000/docs


(.venv) (base) karthickkumarasamy@Karthicks-MacBook-Air ai-transaction-processor % curl -X POST "http://127.0.0.1:8000/submit" \
-H "Content-Type: application/json" \
-d '[
  {"id": "1", "amount": 50, "currency": "usd"},
  {"id": "2", "amount": 1200, "currency": "usd"}
]'
{"job_id":"2d2111c9-983d-405a-abc8-d28793ceb7a9","status":"queued"}%    

📥 Submit Transactions
curl -X POST "http://127.0.0.1:8000/submit" \
-H "Content-Type: application/json" \
-d '[
  {"id": "1", "amount": 50, "currency": "usd"},
  {"id": "2", "amount": 1200, "currency": "usd"}
]'

🔁 Check Job Status
curl http://127.0.0.1:8000/status/<job_id>

📊 Example Output
{
  "status": "completed",
  "result": {
    "success": 1,
    "failed": 1,
    "transient": 0,
    "permanent": 1,
    "avg_latency_ms": 120
  }
}

📁 Project Structure
ai-transaction-processor/
│
├── app/
│   ├── ai/
│   │   ├── model.py
│   │   ├── train.py
│   │   ├── features.py
│   │
│   ├── core/
│   ├── services/
│   ├── models/
│   ├── api.py
│
├── tests/
│   └── test_model.py
│
├── model.pkl
└── README.md

🎯 Key Highlights
Async processing using asyncio
Controlled concurrency using semaphores
ML-driven anomaly detection
Clean modular architecture
API-driven execution model

👨‍💻 Author
Karthick Kumarasamy
M.Tech (Data Science & Machine Learning)
Telecom + AI/ML Engineer



---

## ✅ What I fixed (so you don’t face issues)

- Proper Markdown code blocks (```bash, ```json, ```text)
- Clean indentation (GitHub renders correctly)
- No mixed formatting issues
- Ready for direct paste into GitHub

---

## 🚀 If you want next upgrade

I can enhance this to:

- ⭐ :contentReference[oaicite:0]{index=0}
- 🖼 :contentReference[oaicite:1]{index=1}
- 📊 :contentReference[oaicite:2]{index=2}
- 🔥 :contentReference[oaicite:3]{index=3}

Just say:
👉 **“make it standout GitHub README”**