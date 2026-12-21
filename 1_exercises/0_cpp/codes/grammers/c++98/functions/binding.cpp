// uuid: c1bb2690-b610-48eb-bf6d-4584e91a0cb9

//
//  binding.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-31.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

static double func(int a, float b, double c, string d)
{
    cout << "in function: " << d << endl;
    return a + b + c;
}

static void func2(int &a, int &b)
{
    std::cout << "call f()" << std::endl;
     ++a;
     ++b;
     std::cout << "a: " << &a << ", " << a << std::endl;
     std::cout << "b: " << &b << ", " << b << std::endl;
}

} // === compiling unit namespace end

void binding_main()
{
    auto f = std::bind(&func2, std::placeholders::_1, std::placeholders::_2);

    int a = 0, b = 0;
    int & ra = a;

    std::cout << "before call f()" << std::endl;
    std::cout << "a: " << &a << ", " << a << std::endl;
    std::cout << "b: " << &b << ", " << b << std::endl;

    f(a, std::ref(b));

    std::cout << "after call f()" << std::endl;
    std::cout << "a: " << &a << ", " << a << std::endl;
    std::cout << "b: " << &b << ", " << b << std::endl;
}
