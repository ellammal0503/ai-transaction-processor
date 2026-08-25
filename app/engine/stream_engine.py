import asyncio

STOP = object()  # sentinel


class StreamEngine:

    def __init__(self, processor):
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

            try:
                await self.processor.process_one(tx)
            finally:
                self.queue.task_done()

    async def run(self, stream, workers=5):
        # start producer
        producer_task = asyncio.create_task(self.producer(stream))

        # start workers
        worker_tasks = [
            asyncio.create_task(self.worker())
            for _ in range(workers)
        ]

        # wait for producer
        await producer_task

        # wait until all tasks processed
        await self.queue.join()

        # stop workers
        for _ in range(workers):
            await self.queue.put(STOP)

        # wait for workers to exit
        await asyncio.gather(*worker_tasks)

        return self.processor.metrics.summary()