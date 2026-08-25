import asyncio
import random
from app.services.processor import TransactionProcessor
from app.engine.stream_engine import StreamEngine

async def main():
    stream = [
        {"id": i, "amount": random.randint(1, 100), "currency": "usd"}
        for i in range(100)
    ]

    processor = TransactionProcessor(concurrency_limit=5)
    engine = StreamEngine(processor)

    result = await engine.run(stream, workers=10)
    print(result)

if __name__ == "__main__":
    asyncio.run(main())