data=bytes([65,66,67])
print(type(data))
print(data)
for c in data:
    print(type(c))
    print(c)
l = list(data)
print(l)
l[1] = 68
print(l)
d = bytes("".join(str(x) for x in l).encode("utf-8"))
print(d)

n = (str(x) for x in l)
print(type(n))
