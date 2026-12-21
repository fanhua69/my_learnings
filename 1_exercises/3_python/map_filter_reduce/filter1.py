l=[1,2,3,4]

l2=filter(lambda x : x % 2 == 0, l)
print(list(l2))

t1=(1,2,3,4,5,6)
t2=filter(lambda x : x % 2 == 1, t1)
print(tuple(t2))
