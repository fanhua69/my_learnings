
data = bytearray(b'hello')
print(data)

for x in data:
    print(x)

import copy 

o = [1,2,3,[4,5,6]]
s = copy.deepcopy(o)
o[3][1] = 23432
print(s)


