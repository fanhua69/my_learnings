// uuid: 7543910a-a3c2-40f8-baa3-4af85c7acdb6

//
//  literals.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-11.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

std::string operator "" _Pound (const char *p1, size_t l)
{
    return std::string(p1) + " Pount";
}

long operator "" _kg ( unsigned long long x)
{
    return x * 1000;
}

long double operator "" _mg (long double x)
{
    return  x / 1000;
}

} // === compiling unit namespace end

void literals_main()
{
    string s = R"AAA()AAA";
    cout << s << endl;

    string su = "123"_Pound;
    cout << su << endl;

    cout << 1_kg / 1.2_mg << endl;
}
