
def coroutine_example():
    print("Start coroutine")
    x = yield
    print(f"Received:{x}")
    z = yield 222
    y = yield
    print(f"Received:{y}")


coro = coroutine_example()
next(coro)
coro.send(10)
val = next(coro)
print(val)
coro.send(20)
