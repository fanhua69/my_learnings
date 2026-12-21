l = [1,2,3]
l2 = list(x for x in l)
print(l2)

def gen(n):
    for i in range(n):
        yield i * 10

l3 = list(gen(10))
print(l3)