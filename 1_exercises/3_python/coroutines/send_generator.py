def gen():
    val = yield
    print (f"Received: {val}")
    yield val * 2

g = gen()
print("Next:", next(g))
print("Next 2:" , g.send(10))
print("Next 3: " , next(g))

