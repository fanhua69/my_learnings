// uuid: 5058927f-5a94-4f4a-aee9-2506fd0877c3

//
//  for_each1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void for_each1_main()
{
    vector<int> v{1,2,3,4,5};
    for_each(v.begin(), v.end(), [](int &a) {a*=2;});
    printc(v);

    int sum = 0;
    for_each(v.begin(), v.end(), [&sum](int &a) { sum+= a;});
    printc(sum);
}
