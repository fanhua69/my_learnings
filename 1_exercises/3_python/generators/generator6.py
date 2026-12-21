
def myg(n):
    i = 0
    while i < n:
        yield i
        i+=1


g = myg(5)
try:
    while True:
        print(next(g))
except StopIteration:
    pass


