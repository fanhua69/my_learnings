a={1,2,3}
b={3,4,5}
print(a|b)
print(a & b)
print(a - b)
print(a ^ b)

print(a.union(b))
print(a.intersection(b))
print(a.difference(b))
#print(a.intersection_update(b))

print({1,2,3} <= {1,2,3})
print({1,2,3}>{2})
print({1,2,3}>={1,2,3})
print({1,2}.isdisjoint({3,5}))
print({1,2}.union({3,4}))

for x in a :
    print(x)

s={1,2,3,4,5}
tr=[x for x in s if x % 2 == 0]
for x in tr:
    s.remove(x)
print(s)

s={1,2,3,4,5}
for x in set(s):
    if x % 2 == 0:
        s.remove(x)

print(s)

s={1,2,3,4,5}
s={x for x in s if x % 2 == 1}
print(s)

