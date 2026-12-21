import numpy as np

a = np.array([1,2,3],dtype='int16')
print(a)

b = np.array([[1,2,3],[4,5,6]],dtype='int16')
print(b)

print(b.ndim)
print(b.shape)
print(type(b))
print(b.dtype)
print(a.dtype)
print(a.itemsize)
print(b.itemsize)
print(a.size * a.itemsize)
print(b.size * b.itemsize)
print(a.nbytes)
print(b.nbytes)
