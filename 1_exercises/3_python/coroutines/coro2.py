
import asyncio
import random

async def say_hello(i):
    await asyncio.sleep(random.uniform(0.1, 0.5))
    print(f"Hello {i}")

c = say_hello(1)
print(type(c))
