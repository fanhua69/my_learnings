// uuid: 3e287537-47aa-4fbd-b62a-0e4793a59ff6

//
//  parameter.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-07.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void paramteter_test_fun(int n, int m)
{
};

int fun1()
{
    cout << "fun1 " << endl;
    return 1;
}

int fun2()
{
    cout << "fun2 " << endl;
    return 2;
}

} // === compiling unit namespace end

void parameter_main()
{
    paramteter_test_fun(fun1(), fun2());
}