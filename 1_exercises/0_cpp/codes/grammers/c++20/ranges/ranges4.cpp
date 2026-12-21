// uuid: 9310fa1f-99a9-4499-8f74-f862cce229d1

//
//  ranges4.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-22.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void ranges4_main()
{
    std::list<int> l {0,1,2,3,4,5,6,7,8,9};
    std::list<int> v{6,7,8,9};

    auto it = v.begin();
    auto it3 = std::next(it, 1);
    std::advance(it3, 1);
    ranges::generate(v.begin(), it3, [](){return 1;});

    cout << std::ranges::distance(l) << endl;

    for(auto x : v)
        cout << x << endl;
}
