
from functools import reduce

l1 = [1,2,3]
l2 = [3,4,5]

l4 = list(map(lambda x , y : x + y, l1, l2))
print(l4)


l5=list(filter(lambda x: x % 2  == 0, l1))

print(l5)

l6=reduce(lambda x, y : x + y, l1, 0)

print(l6)

print([1]* 10)
l = [3,2,1,3,4,5,6,7]
l.sort()
print(l)