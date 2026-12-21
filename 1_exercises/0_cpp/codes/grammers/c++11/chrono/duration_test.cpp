// uuid: 030cdbe1-4eea-4f80-83da-e1a2eb95c670

//
//  duration_test_2.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-01.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

static void foo()
{
    for(int i = 0; i < 1000; i++)
    {
        int n = i * 234 *2314 * 324;
    }
}

} // === compiling unit namespace end

void duration_test_main()
{
    std::chrono::time_point p1 = std::chrono::steady_clock::now();
    foo();
    std::chrono::time_point p2 = std::chrono::steady_clock::now();

    std::chrono::duration<double, micro> d1 = p2 - p1;
    std::chrono::duration<double, milli> d2 = p2 - p1;
    std::chrono::seconds s1 = std::chrono::duration_cast<std::chrono::seconds> (p2-p1); // cannot convert to int , s1 is int;

    cout << typeid(d1).name() << endl;

    cout << d1.count() << endl;
}

