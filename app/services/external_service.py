import asyncio
import random

class ExternalService:
    async def call(self, tx):
        await asyncio.sleep(0.05)

        r = random.random()

        if r < 0.1:
            raise TimeoutError("Network timeout")
        elif r < 0.15:
            return {"status": 400, "message": "Invalid business rule"}
        else:
            return {"status": 200, "message": "OK"}