import numpy as np

import time

a = list(range(10_100_000))
b = np.arange(10_100_100)

t0=time.time()
a2=[x+1 for x in a]
print("List:", time.time() - t0)

t0=time.time()
b2=b + 1
print("Numpy:", time.time() - t0)


