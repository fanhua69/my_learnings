
import numpy as np


d1= np.array([1,2,3]);
d2 = np.array([[4],[5],[6]])
print("Dot:\n", np.dot(d1,d2))
print("matmul:\n", np.matmul(d1,d2))
print(d1 @ d2)
print(d1 + d2)
print(d1 - d2)
print(d1 * d2)
print(d1 / d2)
d3=np.array([[1,3,5,7]]).T
print(d3)
print(d2)

d4=np.array([1,2,3]).reshape(-1,1)
print(d4)
print(np.array([5,6,7])[:,None, None])



a = np.array([50,10,30])
idx = np.argsort(a)
print("index:", idx)
print(a[idx])

