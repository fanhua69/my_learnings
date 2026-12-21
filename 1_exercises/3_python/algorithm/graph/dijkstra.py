
from math import inf
from collections import deque
import heapq

def dijkstra1(g:list[list[tuple[int,int]]], source:int, target: int)->list[int]:

    N = len(g)
    ws = [inf] * N
    q = []
    pre = [-1] * N

    heapq.heappush(q, (0,source))
    ws[source] = 0

    while q:
        w, u = heapq.heappop(q)
        if w > ws[u]:
            continue

        if u == target:
            break

        for v, dv in g[u]:
            d = w + dv
            if d < ws[v]:
                ws[v] = d
                pre[v] = u
                heapq.heappush(q, (ws[v],v))


    path = deque()
    t = target
    while t != -1:
        path.appendleft(t)
        t = pre [t]
        
    path = list(path)
    
    
    return path, ws[target]

graph = [
    [(1, 2), (2, 4)],  # 节点0的邻居
    [(2, 1), (3, 7)],
    [(3, 3)],
    []
]

print(dijkstra1(graph, 0, 3))  # 输出 8