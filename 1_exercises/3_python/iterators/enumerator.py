
from typing import List

def findpair(l:List, target):
    d = {}
    for i, x in enumerate(l):
        if target - x in d.keys():
            print(i, d[target-x])
        d[x] = i
 
l=[1,2,3,4,5]
findpair(l, 6)

