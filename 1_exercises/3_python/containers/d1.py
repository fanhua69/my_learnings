d1={'x':1}
d2={'y':2}

d3={**d1, **d2}
print(d3)


d4 = d1 | d2
print(d4)

v = d4.setdefault('x',222);
print(v)

d1.update(d2)
print(d1)

for k in d1:
    print(k)

for v in d1.values():
    print(v)

for k, v in d1.items():
    print(k, v)

value = d1.pop('x')
print(value)
value = d1.pop('zz', 1234)
print(value)

d1.clear()
print(d1)

d = {x : x * 2 for x in range(10)}
print(d)

l=[211,3212,43213,43214234]
d = {x : l[x] for x in range(len(l))}
print(d)
