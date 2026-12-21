

import functools
lis = [1,3,4,6,7,8]

print(functools.reduce(lambda a,b : a+b, lis))

print(functools.reduce(lambda a,b : a if a > b else b,lis))

