// uuid: 0d3cce96-a249-4ad9-90a6-dab7e63b21fb

//
//  thread_copy.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-05.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void thread_copy_main()
{
    std::thread th;
    th = std::thread([](){cout << "in thread " << endl; return 1;});

    std::thread th2 = std::move(th);

    th2.join();
}
