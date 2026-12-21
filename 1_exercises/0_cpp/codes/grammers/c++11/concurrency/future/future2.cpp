// uuid: e3d659ec-e251-4809-a28a-774a061f8352

//
//  future2.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-28.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int calc()
{
    std::this_thread::sleep_for(std::chrono::seconds(3));
    return 1;
}

} // === compiling unit namespace end

void future2_main()
{
    std::future<int> f = std::async(calc);
    std::cout << f.get() << std::endl;
}
