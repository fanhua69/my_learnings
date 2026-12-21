// uuid: 9cbeb906-3289-43b7-9df9-c07ea1d1b6a6

//
//  span1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-11-11.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void modify(std::span<int> &s)
{
    cout << s.size() << endl;
    cout << s.extent << endl;
    printc(s.subspan(3,5));
}

decltype(auto) aaaaddd(int x)
{
    int y = x;
    return (x);
}

} // === compiling unit namespace end

void span1_main()
{
    std::vector<int> v(20,1) ;
    std::iota(v.begin(), v.end(), 1);
    printc(v);

    std::span <int> s = std::span(v);
    printc(s);
    s[1] = 10101;
    printc(s);

    modify(s);

    auto d = aaaaddd(10);
    cout << typeid(d).name() << endl;

    int a = 0b1010'1011;
    cout <<  a << endl;
}
