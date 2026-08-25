import uuid
import asyncio
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any

from app.services.processor import TransactionProcessor
from app.engine.stream_engine import StreamEngine

app = FastAPI(title="AI Job Queue System")

processor = TransactionProcessor(concurrency_limit=5)
engine = StreamEngine(processor)

jobs: Dict[str, Dict[str, Any]] = {}

class TransactionRequest(BaseModel):
    id: str
    amount: float
    currency: str = "usd"
    timestamp: float | None = None

@app.post("/submit")
async def submit(requests: List[TransactionRequest]):

    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "status": "queued",
        "result": None
    }

    stream = [r.model_dump() for r in requests]

    # run in background
    asyncio.create_task(run_job(job_id, stream))

    return {
        "job_id": job_id,
        "status": "queued"
    }

async def run_job(job_id: str, stream: List[dict]):
    try:
        jobs[job_id]["status"] = "processing"

        result = await engine.run(stream, workers=5)

        jobs[job_id]["status"] = "completed"
        jobs[job_id]["result"] = result

    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["result"] = str(e)

@app.get("/status/{job_id}")
async def get_status(job_id: str):

    if job_id not in jobs:
        return {"error": "job not found"}

    return jobs[job_id]