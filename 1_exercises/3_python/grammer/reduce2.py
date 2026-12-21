
import functools

l=[1,2,3,4,5]

n = functools.reduce(lambda a, b: a+b, l)
print(n)

n = functools.reduce(lambda a,b : a if a>b else b, l)

print(n)
