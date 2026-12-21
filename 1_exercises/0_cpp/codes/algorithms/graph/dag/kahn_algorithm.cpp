// uuid: 451e1366-f3e4-47f6-9192-964bf9949bcf

#include "headers.h"

namespace // === compiling unit namespace start
{

static vector<int> topological_sort(int n, const vector<vector<int>> & graph)
{
    vector<int> indegree(n,0);

    for (int u = 0; u < n; ++u)
    {
        for(int v : graph[u])
            ++indegree[v];
    }

    queue<int> q;
    for(int i = 0; i < n; ++i)
    {
        if(indegree[i] == 0)
        {
            q.push(i);
        }
    }

    vector<int> result;
    while(!q.empty())
    {
        int u = q.front();
        q.pop();
        result.push_back(u);

        for(int  v : graph[u])
        {
            --indegree[v];
            if(indegree[v] ==0)
            {
                q.push(v);
            }
        }
    }

    // 4. check if there is a loop:
    if(result.size()!=n)
        return {};
    return result;
}

} // === compiling unit namespace end

void kahn_algorithm_main()
{
      int n = 6;

    vector<vector<int>> graph(n);

    graph[0].push_back(2); // 0 -> 2
    graph[1].push_back(2); // 1 -> 2
    graph[2].push_back(3); // 2 -> 3
    graph[2].push_back(4); // 2 -> 4
    graph[3].push_back(5); // 3 -> 5
    graph[4].push_back(5); // 4 -> 5

    auto result = topological_sort(n, graph);

    for (int v : result) {
        cout << v << " ";
    }
}
