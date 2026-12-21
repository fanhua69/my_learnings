// uuid: e86c48f7-4e99-4043-8f8e-9dcad0bd25ad

//
//  shared_future.cpp
//  testcpp3
//
//  Created by hua fan on 2025-11-06.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void shared_future_main()
{
    std::shared_future<int> f = std::async([](){std::this_thread::sleep_for(1s); return 10;});
//    std::shared_future<int> fs = f.share();
    f.get();
    f.get();

    auto ff = f;
}
