def coroutine_example():
    print("Start coroutine")
    x = yield
    print(f"Received:{x}")
    z = yield 222  # Coroutine pauses here and yields 222
    y = yield
    print(f"Received:{y}")

coro = coroutine_example()
next(coro)             # Starts the coroutine, pauses at `x = yield`

coro.send(10)          # Resumes, `x` becomes 10, coroutine pauses at `z = yield 222`

val = coro.send(None)  # Resumes, coroutine returns `222` from the previous yield. The sent `None` is now discarded.
print(f"Value received by `val`: {val}") # This will print: "Value received by `val`: 222"

coro.send(20)          # Resumes, `y` becomes 20, coroutine ends and raises StopIteration