
from typing import List
from copy import deepcopy

def func2(l:list[int]):
    x = deepcopy(l)
    l.clear()
    l.extend( [d for d in x if d !=3])

l = [0,1,2,3,3,3,3,4,5,6]
func2(l)
print(l)
