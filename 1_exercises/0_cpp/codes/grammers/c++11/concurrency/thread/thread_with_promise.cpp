// uuid: ba19dcad-a436-4fb8-8e91-4a1bc90f5bb6

//
//  thread_with_promise.cpp
//  testcpp3
//
//  Created by hua fan on 2025-11-07.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int func(float f)
{
    return f* 10;
}

} // === compiling unit namespace end

void thread_with_promise_main()
{
    std::packaged_task<int(float)> p(func);
    std::future<int> fu = p.get_future();

    std::thread t(std::move(p),1234.234f);

    int n = fu.get();
    cout << n << endl;
    t.join();
}
