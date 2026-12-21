// uuid: 14f339ab-4f8a-433b-9533-4216519581e2

//
//  async_collect.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-16.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

thread_local int thread_local_counter;
std::mutex coutlock;

int worker(int id)
{
    for(int i = 0; i < 5; ++i)
    {
        thread_local_counter ++;
        {
            std::unique_lock<std::mutex> lk(coutlock);
            cout << "Thread : " << id << ", thread_local counter:" << thread_local_counter << endl;
        }
    }

    return thread_local_counter;
}

} // === compiling unit namespace end

void async_collect_main()
{
    vector<std::future<int>> gc;
    for(int i = 0; i < 5; ++i)
    {
        gc.push_back(std::async(std::launch::async, worker, i));
    }

    int sum = 0;
    for(auto &f : gc)
        sum+=f.get();

    cout << sum << endl;
}
