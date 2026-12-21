// uuid: eae59b8d-5f9e-4950-86ec-3a3efd291a0b

//
//  jthreadmain.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-27.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

std::atomic<long long> dataj{10};
std::array<long long, 5> return_values{};

void do_work(int thread_num)
{
    long long val = dataj.fetch_add(1,std::memory_order_relaxed);
    return_values[thread_num] = val;
}

} // === compiling unit namespace end

void jthreadmain_main()
{
    {
        std::thread th0{do_work, 0};
        std::thread th1{do_work, 1};
        std::thread th2{do_work, 2};
        std::thread th3{do_work, 3};
        std::thread th4{do_work, 4};
        th0.join();
        th1.join();
        th2.join();
        th3.join();
        th4.join();
    }

    cout << "Result:" << dataj << '\n';

    for(long long val : return_values)
        cout << "Seend values:" << val << endl;
}
