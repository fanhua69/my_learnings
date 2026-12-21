def coroutine_example():
    print("Start coroutine")
    x = yield
    print(f"Received:{x}")
    z = yield 222   # 协程暂停，这里 yield 返回 222 给外部
    y = yield
    print(f"Received:{y}")

coro = coroutine_example()
next(coro)            # 启动协程
coro.send(10)         # x = 10
val = coro.send(None) # 发送 None 给 z，外部接收 yield 222 返回值
print(val)
coro.send(20)         # y = 20
