from typing import List, Tuple

def dfs(matrix: List[List[int]], cr: int, cc: int, route: List[Tuple[int,int]], end: Tuple[int,int]):
    row, col = len(matrix), len(matrix[0])

    # 越界或障碍物
    if not (0 <= cr < row and 0 <= cc < col):
        return None
    if matrix[cr][cc] == 1:
        return None

    route.append((cr, cc))

    if (cr, cc) == end:
        return route

    directions = [(0,1), (1,1), (1,0)]  # 右、右下、下
    for dr, dc in directions:
        r = dfs(matrix, cr+dr, cc+dc, route, end)
        if r:
            return r

    route.pop()
    return None

matrix = [[0,0,0],[1,1,0],[1,1,0]]
r = dfs(matrix, 0, 0, [], end=(2,2))
print(r)
