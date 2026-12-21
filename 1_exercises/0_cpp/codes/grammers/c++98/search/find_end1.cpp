// uuid: b267f603-93d2-4b6b-9e61-6c593a28635a

//
//  find_end1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-12.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void find_end1_main()
{
    std::vector<int> v{1,2,2,2,2,3,4,5};
    auto it = std::find(v.rbegin(), v.rend(), 2);
    if(it != v.rend())
    {
        cout << v.rend() - it - 1 << endl;
    }
}
