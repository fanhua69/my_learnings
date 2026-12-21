

from typing import List
import debugpy
print (debugpy.__file__)


allrs = []

def dfs(matrix: List[List[int]], cr:int, cc: int, route: List[List[int]]):

    row = len(matrix)
    col = len(matrix[0])

    if cr >= row or cc >= col:
        return None

    if matrix[cr][cc] == 1:
        return None

    route.append([cr,cc])
    if cr == row-1 and cc == col -1 :
        allrs.append(route.copy())
        route.pop()
        return

    ds = [(0,1),(1,0)]  # 右、右下、下
    for dr, dc in ds:
        dfs(matrix, cr+dr, cc+dc, route)

    route.pop()
    return None

matrix = [[0,0,0],[0,1,0],[0,0,0]]
dfs(matrix, 0,0 , [])

print(allrs)




