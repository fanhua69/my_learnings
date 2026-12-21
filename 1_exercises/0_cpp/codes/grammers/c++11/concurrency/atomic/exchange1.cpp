// uuid: 174cdc14-c7ff-4b5e-ab02-b81298010252

//
//  exchange1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-27.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

atomic<bool> lk;
std::atomic<size_t> loops{0};

void mylock()
{
    while(lk.exchange(true))
    {}
}

void inc_atomic()
{
    std::size_t c = loops.load(std::memory_order_relaxed);
    while(c < INT_MAX - 1)
    {
        if(loops.compare_exchange_weak(c, c+1,
                                   std::memory_order_acq_rel,
                                   std::memory_order_relaxed))
        {
            return;
        }
    }
}

} // === compiling unit namespace end

void exchange1_main()
{
    for(size_t i  = 0; i < 1000; ++i)
    {
        cout << i << endl;
        inc_atomic();
    }

    size_t n = loops.load(std::memory_order_acquire);
}
