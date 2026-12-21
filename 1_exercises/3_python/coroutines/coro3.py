
import asyncio

async def t(i: int):
    print("start t", i)
    await asyncio.sleep(1)
    print("end   t", i)

async def main():
    ts = [ asyncio.create_task(t(i)) for i in range (5)]
    for a in ts:
        await a


asyncio.run(main())

