// uuid: e11d14dd-50de-4be1-ab59-55792dd1765a

//
//  user_defined_literals1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int operator ""_km(unsigned long long n)
{
    return n * 1000;
}

int operator ""_ton(long double d)
{
    return d * 1000;
}

} // === compiling unit namespace end

void user_defined_literals1_main()
{
    int n = 123_km;
    cout << n << endl;

    vector<int> v {1,2,3,6};
    v.push_back(7);

    int m = 1324.123_ton;
    cout << m << endl;
}
