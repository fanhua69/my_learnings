// uuid: 62efbab3-28e8-40c7-ae85-2abab24a1f84

//
//  union_anonymous.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-29.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void union_anonymous_main()
{
    union
    {
        int a;
        const int *p;
    };

    a = 1;
    int b = 10;
    p = &a;
    cout << p << endl;
    cout << a << endl;
    cout << *p << endl;
}
