import numpy as np

a = np.array([1,2,3])
print(a)

b = np.array([[1,2,3], [4,5,6]])
print(b)

print(a.shape)
print(b.shape)
print(a.dtype)
print(b.dtype)
print(a.size)
print(b.size)
print(a.ndim)
print(b.ndim)

a = np.ones((3,4))
b = np.ones((4,4))
print(a)
print(b)
print(a @ b)
print(np.dot(a,b))
print(type(a))
print(a @b.T)

c = np.eye(3)
print(c)

r1 = np.arange(1,10,2)
print(r1)
print(type(r1))

r2 = np.linspace(1,100,5)
print(r2)

print("-", r1 - r2)
print("*", r1 * r2)
print("+", r1 + r2)
print("/", r1 / r2)

print(np.sin(r1))
print(np.sqrt(r1))
print(np.exp(r1))
print(np.log(r1))

r1=np.ones((2,3));

print("sum:", r1.sum())
print("mean:", r1.mean(axis=1))
print("std:", r1.std())
print("min,max:", r1.min(), r1.max())
print(r1.sum(axis = 0))

# reshapint arrays:
a = np.arange(6)
print(a)
a = np.arange(11, 20, 1.1, np.complex128)
print(a)