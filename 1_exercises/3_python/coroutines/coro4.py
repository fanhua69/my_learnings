import asyncio

async def task(s: str, i: int):
    print("Task ", i, f" , {s}")
    await asyncio.sleep(1)
    print("End Task:", i)
    return f"Done {i}"

async def main():
    l = await asyncio.gather(task("a",1), task("b", 2), task("c", 3), task("d",5))
    for r in l:
        print (r)

async def main2():
    ts = [asyncio.create_task(task("a",i)) for i in range (10)]
    for a in ts:
        r = await a
        print ("Done task a:" , r)

asyncio.run(main2())


