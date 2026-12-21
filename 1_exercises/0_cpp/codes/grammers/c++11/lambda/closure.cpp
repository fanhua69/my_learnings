// uuid: c7021f44-84f0-4cdc-b55d-08659bdef195

//
//  closure.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-31.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

using foo = void(int);

void functional( void (*f)(int) )
{
    f(1);
}

void functional2( void(*f)(int))
{
    f(1);
}

void functional3( foo f )
{
    f(1);
}

void f2(int n)
{
    cout << n * 2 << endl;
}

} // === compiling unit namespace end

void closure_main()
{
    auto f = [](int value)
    {
        cout << value << endl;
    };

    functional2(f);
    functional2(f2);
    f(1);
}
