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
            except TimeoutError:
                if attempt == self.max_retries:
                    raise
                delay = self.base_delay * (2 ** attempt) + random.uniform(0, 0.05)
                await asyncio.sleep(delay)