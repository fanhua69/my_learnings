

from math import inf



def bellman_ford_1(graph: list[list[tuple[int,int]]], source:int)->int:

    N = len(graph)
    ds = [inf] * N
    ds[source] = 0

    for _ in range(N-1):
        flag = False
        for u, l in enumerate(graph):
            if ds[u] == inf:
                continue

            for v, w in l:
                if ds[u] + w < ds[v]:
                    ds[v] = ds[u] + w
                    flag = True
        if not flag:
            break

    flag = False
    for u, l in enumerate(graph):
        if ds[u] == inf:
            continue

        for v, w in l:
            if ds[u] + w < ds[v]:
                ds[v] = ds[u] + w
                flag = True

    if flag:
        raise ValueError("There are minus cycles")


    return ds


graph = [
    [(1,100),(2,200)],
    [(3,50)],
    [(3,20)],
    [(3, 0)]
]

print(bellman_ford_1(graph, 0))
