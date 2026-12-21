// uuid: d4a77e37-5c22-47d5-bf50-d4a29fcb56c6

//
//  mergesort.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-11.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

std::vector<int> merge(vector<vector<int>> &arr)
{
    int N = arr.size();
    std::vector<int> res;
    std::priority_queue<pair<int,int>, vector<pair<int,int>>, std::greater<>> q;

    vector<int> indexs(N, 0);
    for(int i = 0; i < N; i++)
    {
        q.push(pair<int,int>(arr[i][indexs[i]], i));
    }

    while(!q.empty())
    {
        auto [v, j] = q.top();
        q.pop();
        res.push_back(v);
        indexs[j]++;

        if(indexs[j] < arr[j].size())
        {
            q.push({arr[j][indexs[j]], j});
        }
    }

    return res;
}

} // === compiling unit namespace end

void mergesort_main()
{
    std::vector<int> v1{1,2,3,7,8,9};
    std::vector<int> v2{4,5,6};
    std::vector<int> v3{4,5,6};

    vector<vector<int>> p{v1,v2, v3};
    auto v = merge(p);
    printc(v);
}
