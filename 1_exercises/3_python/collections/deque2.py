from collections import deque

graph = {
    'A':['B', 'C'],
    'B':['A','D','E'],
    'C':['A','E'],
    'D':['B'],
    'E':['B','C']
}

def bfs_shortest_path(graph, start, goal):
    
    parents = {start:None}
    visited = set([start])
    q = deque([start])
    last_node = None

    while(q):
        last_node = q.popleft()
        
        if last_node == goal:
            break
        
        for nn in graph[last_node]:
            if nn not in visited:
                visited.add(nn)
                parents[nn] = last_node
                q.append(nn)

    path = []
    while last_node :
        path.append(last_node)
        last_node = parents[last_node]
         
    return path

print(bfs_shortest_path(graph, 'A', 'E'))


