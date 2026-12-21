

def kosaraju2(graph):
    n = len(graph)
    visited = [False] * n
    visit_order = []

    def dfs1(u):
        visited[u] = True
        for v in graph[u]:
            if not visited[v]:
                dfs1(v)

    for u in graph:
        dfs1(u)

    print(visited)

    #reverse the graph:
    graph_reversed = [[] for _ in range(n)]
    for u in graph:
        for v in graph[u]:
            graph_reversed[v].append(u)


    print(graph_reversed)

    visited = [False for _ in range(n)]
    def dfs2(u):
        visited[u] = True
        component.append(u)
        print("Appending:", u)
        for v in graph_reversed[u]:
            if not visited[v]:
                dfs2(v)

    components = list()
    for i in range(n):
        print("Checkiing:", i)
        if not visited[i]:
            component = []
            dfs2(i)
            print("C:", component)
            components.append(component)
            print("Components:", components)

    print(components)
        
        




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

kosaraju2(graph)