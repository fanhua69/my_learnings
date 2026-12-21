def g1():
    yield 1
    yield 2
    yield 3


g = g1()
print(next(g))
print(next(g))
print(next(g))
print(next(g))
