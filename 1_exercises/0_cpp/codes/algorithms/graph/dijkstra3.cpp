// uuid: fc32b653-5ebb-48d1-9913-70e3a4c04b9a

//
//  dijkstra3.cpp
//  cppexer5
//
//  Created by hua fan on 2025-11-28.
//

//#include <functional>

#include "headers.h"

namespace // === compiling unit namespace start
{

    double dijkstra3(vector<vector<pair<int,int>>>& g, int source, int target)
    {
        std::priority_queue<pair<int,int>, vector<pair<int,int>>, greater<>> q;
        int N = g.size();
        vector<int> ws(N, INT_MAX);
        ws[source] = 0;
        q.push({0, source});

        while(q.size())
        {
            auto [w, u] = q.top();
            q.pop();
            if(w > ws[u]) continue;

            if(u == target)
                break;

            for(auto [ v, dv ] : g[u])
            {
                int d = w + dv;
                if(d < ws [v])
                {
                    ws[v] = d;
                    q.push({ws[v], v});
                }
            }
        }

        return ws[target];
    }

} // === compiling unit namespace end

void dijkstra3_main()
{
    vector<vector<pair<int,int>> >g =
    {
        {{1,1},{2,2}},
        {{2,3}},
        {{3,2}},
        {}
    };

    auto d = dijkstra3(g,0 , 3);
}
