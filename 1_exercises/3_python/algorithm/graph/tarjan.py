
from typing import List
from typeguard import typechecked

@typechecked
def tarjan(graph:list[list[int]])->List[List[int]]:
    for i, v in enumerate(graph):
        print (i, ":", v)

    N = len(graph)
    timestamp = [0]
    dfn = [-1] * N
    low = [-1] * N
    instack = [False] * N
    st = []
    sscs = []

    def dfs(u):
        nonlocal timestamp
        dfn[u] = low[u] = timestamp[0]
        timestamp[0] += 1

        instack[u] = True
        st.append(u)

        for v in graph[u]:
            if dfn[v] == -1:
                dfs(v)
                low[u] = min(low[u], low[v])
            elif instack[v]:
                low[u] = min (low[u], dfn[v])

        if low[u] == dfn[u]:
            ssc = []
            while True:
                n = st.pop()
                ssc.append(n)
                instack[n] = False
                if n == u:
                    break

            sscs.append(ssc)

    for i in range(N):
        if dfn[i] == -1:
            dfs(i)


    return sscs


graph = [[1],[2],[0],[0],[3]]
print(tarjan(graph))
