
from copy import copy
from copy import deepcopy

l1 = [1,2,3,[4,5,6]]
l2 = ["Alice", "bob", "tes", "ggg"]


l4 = deepcopy(l1)
print(l1, l4)
print(id(l1), id(l4))
l1[3][2] = 15
print(l1, l4)



a = [1,2,3]
b = ("a", "b", "c")
c = {1:2, 3:5,5:6}
d = zip(a,b,c )
e, f,g  = zip(*list(d))
print(e,f,g)


d = globals()
print(d)

from abc import ABC

class A(ABC):
    data1= "aa"
    def __init__(self):
        self.data2 = "bb"

a = A()

b = A()
a.data3 = "bal"

print(a.data3)
#print(b.data3)

A.data4 = "data4"
print(a.data4)
print(b.data4)