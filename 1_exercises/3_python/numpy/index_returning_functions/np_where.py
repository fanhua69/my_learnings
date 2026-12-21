import numpy as np


a=np.array([4,6,2,2,1,1,2,3,1,5,6,7,8,10,11,7])
b=np.array([6,6,6,6,1])

print(a[np.argpartition(a, 7)])
