// uuid: bd099997-6eba-4fd6-ae8d-b503a4e56260

//
//  shared_mutex.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-08.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

std::shared_mutex shared_mutex_mu;
string shared_mutex_data;

void reader()
{
    std::shared_lock<std::shared_mutex> lock(shared_mutex_mu);
    auto s = shared_mutex_data;
}

void writer()
{
    std::unique_lock<shared_mutex> lk(shared_mutex_mu);
    shared_mutex_data = "aaaa";
}

} // === compiling unit namespace end

void shared_mutex_main()
{
    thread t2[10];
    for(int i = 0; i < 10; i++)
        t2[i] = thread(reader);

    thread tw[10];
    for(int i =0;i < 10; i++)
        tw[i] = thread(writer);

    for(int i = 0; i  < 10; i ++)
    {
        t2[i].join();
        tw[i].join();
    }
}
