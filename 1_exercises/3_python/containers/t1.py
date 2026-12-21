t = 1,2,3
print(type(t))
print(t)
t=1,
print(type(t))

t = tuple([1,2,3])
print(type(t))
print(t[0])
print(t[-1])

t=(1,[2,2,2],3)
t = t * 3
print(t)

print("*"*123)
print((1,2) * 10)

print( 3 in t)

for x in t:
    print(x)

t = 1,2,2,2,3,3,4,4,4,4,4
print(t.count(4))

t = [1,2,2,2,2,2,2]
print(t.count(2))
print(t.index(2))
