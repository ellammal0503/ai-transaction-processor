#!/usr/bin/env python3
from dataclasses import dataclass
from enum import Enum
from typing import Optional
import time


class Status(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"


class ErrorType(str, Enum):
    TRANSIENT = "transient"
    PERMANENT = "permanent"


@dataclass
class Transaction:
    id: str
    amount: float
    currency: str
    timestamp: float


@dataclass
class ProcessResult:
    transaction_id: str
    status: Status
    error_type: Optional[ErrorType] = None
    error_message: Optional[str] = None
    latency_ms: float = 0.0

class TransactionValidator:

    @staticmethod
    def validate(raw: dict) -> Transaction:
        if "id" not in raw:
            raise ValueError("Missing transaction id")

        if float(raw.get("amount", 0)) <= 0:
            raise ValueError("Invalid amount")

        return Transaction(
            id=str(raw["id"]),
            amount=float(raw["amount"]),
            currency=raw.get("currency", "USD").upper(),
            timestamp=float(raw.get("timestamp", time.time()))
        )
    
class Deduplicator:
    def __init__(self):
        self._seen = set()

    def is_duplicate(self, tx_id: str) -> bool:
        if tx_id in self._seen:
            return True
        self._seen.add(tx_id)
        return False
    
from collections import defaultdict

class Metrics:
    def __init__(self):
        self.counters = defaultdict(int)
        self.latencies = []

    def record(self, result: ProcessResult):
        self.counters[result.status] += 1
        if result.error_type:
            self.counters[result.error_type] += 1
        self.latencies.append(result.latency_ms)

    def summary(self):
        return {
            "success": self.counters[Status.SUCCESS],
            "failed": self.counters[Status.FAILED],
            "transient": self.counters[ErrorType.TRANSIENT],
            "permanent": self.counters[ErrorType.PERMANENT],
            "avg_latency_ms": sum(self.latencies)/len(self.latencies) if self.latencies else 0
        }
import random
import asyncio

class ExternalService:

    async def call(self, tx: Transaction):
        await asyncio.sleep(0.05)

        r = random.random()

        if r < 0.1:
            raise TimeoutError("Network timeout")
        elif r < 0.15:
            return {"status": 400, "message": "Invalid business rule"}
        else:
            return {"status": 200, "message": "OK"}
        
import asyncio
import random

class RetryHandler:

    def __init__(self, max_retries=3, base_delay=0.1):
        self.max_retries = max_retries
        self.base_delay = base_delay

    async def execute(self, func, *args):
        for attempt in range(self.max_retries + 1):
            try:
                return await func(*args)

            except TimeoutError as e:
                if attempt == self.max_retries:
                    raise
                delay = self.base_delay * (2 ** attempt) + random.uniform(0, 0.05)
                await asyncio.sleep(delay)

class TransactionProcessor:

    def __init__(self, concurrency_limit=10):
        self.validator = TransactionValidator()
        self.dedup = Deduplicator()
        self.metrics = Metrics()
        self.service = ExternalService()
        self.retry = RetryHandler()

        self.semaphore = asyncio.Semaphore(concurrency_limit)

    async def process_one(self, raw_tx: dict) -> ProcessResult:
        start = time.time()

        try:
            tx = self.validator.validate(raw_tx)

            if self.dedup.is_duplicate(tx.id):
                return ProcessResult(
                    transaction_id=tx.id,
                    status=Status.FAILED,
                    error_type=ErrorType.PERMANENT,
                    error_message="Duplicate transaction",
                    latency_ms=(time.time() - start) * 1000
                )

            async with self.semaphore:
                response = await self.retry.execute(self.service.call, tx)

            if response["status"] == 200:
                result = ProcessResult(tx.id, Status.SUCCESS)
            elif response["status"] == 400:
                result = ProcessResult(
                    tx.id, Status.FAILED,
                    ErrorType.PERMANENT,
                    response["message"]
                )
            else:
                result = ProcessResult(
                    tx.id, Status.FAILED,
                    ErrorType.TRANSIENT,
                    response["message"]
                )

        except TimeoutError as e:
            result = ProcessResult(
                tx.id if 'tx' in locals() else "unknown",
                Status.FAILED,
                ErrorType.TRANSIENT,
                str(e)
            )

        except Exception as e:
            result = ProcessResult(
                tx.id if 'tx' in locals() else "unknown",
                Status.FAILED,
                ErrorType.PERMANENT,
                str(e)
            )

        result.latency_ms = (time.time() - start) * 1000
        self.metrics.record(result)
        return result

import asyncio

STOP = object()  # ✅ safe sentinel


class StreamEngine:

    def __init__(self, processor: TransactionProcessor):
        self.processor = processor
        self.queue = asyncio.Queue()

    async def producer(self, stream):
        for tx in stream:
            await self.queue.put(tx)

    async def worker(self):
        while True:
            tx = await self.queue.get()

            if tx is STOP:
                self.queue.task_done()
                break

            await self.processor.process_one(tx)
            self.queue.task_done()   # ✅ critical

    async def run(self, stream, workers=5):
        producer_task = asyncio.create_task(self.producer(stream))

        worker_tasks = [
            asyncio.create_task(self.worker())
            for _ in range(workers)
        ]

        await producer_task

        # ✅ wait until ALL tasks are processed
        await self.queue.join()

        # ✅ send stop signal AFTER processing
        for _ in range(workers):
            await self.queue.put(STOP)

        await asyncio.gather(*worker_tasks)

        return self.processor.metrics.summary()    
import random

stream = [
    {"id": i, "amount": random.randint(1, 100), "currency": "usd"}
    for i in range(100)
]

processor = TransactionProcessor(concurrency_limit=5)
engine = StreamEngine(processor)

result = asyncio.run(engine.run(stream, workers=10))
print(result)


'''
[
  {
    "id": "1",
    "amount": 100,
    "currency": "usd"
  },
  {
    "id": "2",
    "amount": 50,
    "currency": "inr"
  }
]
'''

