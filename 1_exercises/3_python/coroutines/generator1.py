g = ( x * x for x in range(10))
def g2(n):
    for i in range(n):
        yield i * 2

gr = g2(10)
for x in gr:
    print(x)
