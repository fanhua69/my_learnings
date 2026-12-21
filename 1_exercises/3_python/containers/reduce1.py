from functools import reduce

l=[1,2,3,4,5]

total = reduce(lambda a,b: a + b, l)
print(total)
print(type(total))


l2=filter(lambda x : x %2 == 0 , l)
print(type(l2))
print(list(l2))

l3=map(lambda x : x *3, l)
print(list(l3))

