def coroutine():
    # 发出 1
    x = yield 1
    print(x)  # 打印收到的 2

    # 发出 3
    y = yield 3
    print(y)  # 打印收到的 4

    # 发出 5
    z = yield 5
    print(z)  # 打印收到的 6

# 使用 coroutine
coro = coroutine()
print(next(coro))      # 输出 1
print(coro.send(2))    # 输出 3 并打印 2
print(coro.send(4))    # 输出 5 并打印 4
try:
    coro.send(6)       # 打印 6
except StopIteration:
    pass
