// uuid: f43e336d-16b0-4e07-91f5-abf0f4054758

//
//  promise_2.cpp
//  testcpp3
//
//  Created by hua fan on 2025-01-01.
//

// Example program

#include "headers.h"

namespace // === compiling unit namespace start
{

void tt(promise<int> &p)
{
    cout << "tt &" << endl;
    std::this_thread::sleep_for(1s);
    p.set_value(123);
}

void gf(future<int> &f)
{
    cout << f.get() << endl;
}

} // === compiling unit namespace end

void promise_2_main()
{
    std::promise<int> a;
    auto f = a.get_future();

    std::thread t2(gf, std::ref(f));
    std::thread t(tt, std::ref(a));
    t.join();
    t2.join();
}
