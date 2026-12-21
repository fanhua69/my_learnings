s=set()
l=frozenset([1,2,3])
s.add(l)

t=(1,2,3)
s.add(t)

ss = {1,2,3}
#s.add(ss)

print(s)

s1={1,2,3}
s2={3, 4,5,6}

b = s1.isdisjoint(s2)
print(type(b))
print(b)

print(s1.intersection(s2))
print(s1.difference(s2))

s=frozenset([frozenset([1,2]),2])
print(s)
