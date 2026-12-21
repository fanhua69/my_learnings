import numpy as np

a=np.array([[1,2,3],[4,5,6]])
print(a)

print(a[0,2])
print(a[1,-1])
print(a[0,:])
print("0:3:", a[1,0:])
print(a[:,1])
print(a[::-1])
print(a[0][-2:])
print(a[0][:-1])
