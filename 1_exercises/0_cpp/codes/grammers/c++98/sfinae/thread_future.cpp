// uuid: b0164db8-158d-4223-8fec-8a9fbeef5a17

//
//  thread_future.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void worker(std::promise<int> p, int n)
{
    int result = n * 2;
    p.set_value(result);
}

} // === compiling unit namespace end

void thread_future_main()
{
    std::promise<int> p;
    std::future<int> f = p.get_future();

    std::thread t(worker, std::move(p), 111);
    cout << f.get() << endl;
    t.join();
}
