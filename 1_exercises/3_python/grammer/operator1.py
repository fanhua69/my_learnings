
import functools
import operator

lis=[1,2,3,4,5]

n = functools.reduce(operator.add, lis)
print(n)

n=functools.reduce(operator.mul,lis)

print(n)

n=functools.reduce(operator.add, ["gsaf", "fdsf", "fdsafsd"])
print(n)
