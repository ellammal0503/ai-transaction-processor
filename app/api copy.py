from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

from app.services.processor import TransactionProcessor
from app.engine.stream_engine import StreamEngine

app = FastAPI()

# ✅ GLOBAL SINGLETONS (IMPORTANT FIX)
processor = TransactionProcessor(concurrency_limit=5)
engine = StreamEngine(processor)

class TransactionRequest(BaseModel):
    id: str
    amount: float
    currency: str = "usd"
    timestamp: float | None = None

@app.post("/process")
async def process_transactions(requests: List[TransactionRequest]):

    stream = [r.model_dump() for r in requests]

    result = await engine.run(stream, workers=5)

    return {
        "status": "completed",
        "result": result
    }

@app.get("/metrics")
async def get_metrics():
    return processor.metrics.summary()