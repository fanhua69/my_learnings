

import asyncio

async def say_hello():
    print("hello")
    await asyncio.sleep(1)
    print("Hello done")


async def say():
    await(say_hello())

asyncio.run(say())
