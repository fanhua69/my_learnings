

from typing import List

def dfs(matrix: List[List[int]], cr:int, cc: int, route: List[List[int]]):

    row = len(matrix)
    col = len(matrix[0])

    if cr == 2 and cc == 2:
        print (row, col , cr, cc)

    if cr >= row or cc >= col:
        return None

    if matrix[cr][cc] == 1:
        return None

    route.append([cr,cc])
    if cr == row-1 and cc == col -1 :
        return route

    r = dfs(matrix, cr, cc+1, route)
    if r:
        return r

    r = dfs(matrix, cr+1, cc+1, route)
    if r:
        return r

    r = dfs(matrix, cr, cc+1, route)
    if r:
        return r    
    
    route.pop()
    return None
    
    



matrix = [[0,0,0],[1,1,0],[1,1,0]]

route = []
r = dfs(matrix, 0,0 , route)
print(r)



