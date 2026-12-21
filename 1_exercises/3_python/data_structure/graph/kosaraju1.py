
def kosaraju(graph):  # graph是邻接表字典: {u: [v1, v2, ...]}
    n = len(graph)
    visited = [False] * n
    finish_order = []
    
    # 第一步：DFS记录结束顺序
    def dfs1(u):
        visited[u] = True
        for v in graph[u]:
            if not visited[v]:
                dfs1(v)
        finish_order.append(u)  # 结束时加入
    
    for u in range(n):
        if not visited[u]:
            dfs1(u)
    
    # 构造反图
    transpose = [[] for _ in range(n)]
    for u in range(n):
        for v in graph[u]:
            transpose[v].append(u)
    
    # 第二步：在反图上按结束顺序逆序DFS
    visited = [False] * n
    scc_list = []
    
    def dfs2(u, component):
        visited[u] = True
        component.append(u)
        for v in transpose[u]:
            if not visited[v]:
                dfs2(v, component)
    
    # finish_order逆序遍历
    for u in reversed(finish_order):
        if not visited[u]:
            component = []
            dfs2(u, component)
            scc_list.append(component)  # 一个强连通分量
    
    return scc_list


graph = {
    0: [1],
    1: [2],
    2: [0, 3],
    3: [4],
    4: [5, 7],
    5: [6],
    6: [4],
    7: [8],
    8: [9],
    9: [7]
}

print(kosaraju(graph))
