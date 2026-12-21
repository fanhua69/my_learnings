import numpy as np

a=np.array([[0,1,2,3,4,5],[10,11,12,13,14,15]])
a[:,2] = [1111,2222]
print(a)

a[0][1:3] =[11,22]
print(a)

a[1][2:3]=[111]
print(a)

b=[1,2,3]
del b[1:2]
print(b)

b=[0,1,2,3,4,5,6,7,8,9,10]
print(b[::-1])
print(b[8:3:-1])


