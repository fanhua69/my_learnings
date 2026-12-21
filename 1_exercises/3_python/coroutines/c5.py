def coro():
    x = yield(1)
    print(x)

    y = yield(3)
    print(y)

    yield(5)

c = coro()

n = next(c)
print(n)
n2 = c.send(2)
print(n2)
n3 = c.send(4)
print(n3)

