// uuid: d2d8efbd-c944-471d-b91e-3a837f1e230e

//
//  async1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-07-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int testasync(int a)
{
    printc("Thread id in the async function:");
    cout << "getting into testasync" << endl;
    std::this_thread::sleep_for(2110ms);
    cout << "slept int testasync" << endl;

    return a * 10;
}

} // === compiling unit namespace end

void concurrency_async_async1_main()
{
    printc("Thread id in the Main function:");

    std::future<int> f = std::async(std::launch::deferred, testasync, 10);

    cout << "after calling async" << endl;
    f.wait();

    int n = f.get();
    cout << "after f.get: " << n << endl;
}
