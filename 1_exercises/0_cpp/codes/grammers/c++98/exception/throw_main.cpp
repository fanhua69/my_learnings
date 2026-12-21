// uuid: 85cb4ef2-b218-4d49-b7b0-abd57b7ffed3

//
//  throw_main.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-27.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void foo()
{
    try
    {
        throw 123;
    }
    catch (const std::exception& e)
    {
        cout << e.what() << endl;
    }
}

} // === compiling unit namespace end

void throw_main_main()
{
    try
    {
        foo();
    }
    catch(int n)
    {
        cout << "Caught" << endl;
    }
}
