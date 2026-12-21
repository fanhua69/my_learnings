import numpy as np

print(np.zeros((5,2),dtype=np.int32))
print(np.zeros((5,2),dtype="f4"))

print(np.ones((2,2),dtype=np.int16))
print(np.full((13,13),99))

a=np.array([[1,2],[3,4]]);
print(np.full_like(a,111));
print(np.full(a.shape,222));

print(np.random.rand(3,4))
print(np.random.sample(a.shape))
print(np.random.randint(100,size=(13,13)))
print(np.random.randint(90,100,size=(13,13)))


print(np.identity(5))

arr = np.array([[1,2,3]])
r1 = np.repeat(arr,3,axis = 0)
print(r1)