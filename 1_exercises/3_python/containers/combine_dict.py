
from typing import Any

def test_args(*args, **kwargs):
    for x in args:
        print(x)

    for k, v in kwargs.items():
        print(k, v)



test_args(1,2,'asdf', name='david', age='13')

l1 = [1,2,3,4,5]
l3= ['a','b','c','d','e']

z = zip(l1, l3)
d1= {k: v for k, v in z}
print(d1)
d2 = {l1[i]: l3[i] for i in range(len(l1))}
print(d2)

d3 = {l1[i]: l3v for i, l3v in enumerate(l3)}
print(d3)

d4 = map(lambda i: (l1[i], l3[i]), range(len(l1)))
print(dict(d4))

print(type(range(10)))


x = 1

if x > 0:
    print("big")
elif x == 0:
    print("equal")
else:
    print ("neg")



for x in range(1,10,2):
    print (x)
    if x == 15:
        break
else:
    print("finally")






