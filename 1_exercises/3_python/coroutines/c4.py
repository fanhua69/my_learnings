def coroutine_example():
    print("Start coroutine")
    x = yield
    print(f"Received:{x}")
    z = yield 222  # Coroutine pauses here and yields 222
    print(f"Received:{z}") # Let's see what z actually is
    y = yield
    print(f"Received:{y}")

coro = coroutine_example()
next(coro)

# The `send()` call that returns 222 to the caller is the one that resumes from the first yield.
val = coro.send(10)  # The value 10 is sent in, and 222 is returned
print(f"Value received by `val`: {val}")

coro.send(None)