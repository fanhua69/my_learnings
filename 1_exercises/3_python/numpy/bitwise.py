
import numpy as np

a1=np.array([[3,2,3],[4,5,6]]);
a2=np.array([[3,8,9],[10,11,12]])

print(a1 | a2)
print(np.bitwise_or(a1,a2))

print(a1 & a2)
print(np.bitwise_and(a1,a2))

print(a1 ^ a2)
print(np.bitwise_xor(a1,a2))

print(~a1)
print(np.invert(a1))

print(a1 << 1)
print(np.left_shift(a1,1))

print(a1 >> 1)
print(np.right_shift(a1,1))

a3 = np.array(([2],[3]))
print("a1:", a1, "a3 * a1", a3 * a1)

g1=np.array([[3,2,3],[4,5,6],[7,8,9]]);
print(np.linalg.inv(g1))
print(np.linalg.det(g1))
g2 = g1*2


na = np.array([1,3,4], ndmin = 2)
print(na)

print("before deletion")
print(g1)
gd = np.delete(g1, 1, axis = 1)
print("after deletion:")
print(gd)

nc = np.array([11,12,13])
print(np.insert(gd, 1, nc, axis = 1))

vsg = np.vstack((g1, nc,g1))
print("vsg:", g1)
print("vsg:", vsg)

print("con:", np.concatenate((g1,g2)))

print("stack:", np.stack((g1,g2)))

print("ravel", np.ravel(g1))

print("ravel order F:", g1.ravel(order='F'))

print(np.expand_dims(g1, axis = 0))

d = np.loadtxt("/Users/huafan/exer/Python/1.txt", delimiter = ',', skiprows = 1, dtype = int)
print(d)

from numpy import genfromtxt
d2=genfromtxt("/Users/huafan/exer/Python/1.txt", delimiter = ',', skip_header = 0,  dtype = float, names = True)
#sd = d[d[:,1].argsort()]
#print("sorted:", sd)
print("d:", d)
print("d2:", d2)


a = np.array([[1,2,3],[2,3,4],[3,4,5]])
av = a[:,0:1]
print(av)


i = a.argmax()
print(i)
print(np.sort(a)[::-1])

