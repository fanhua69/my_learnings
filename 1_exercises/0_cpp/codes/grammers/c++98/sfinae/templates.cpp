// uuid: af18c80a-31c4-4a82-9c76-3882a0db36e5

//
//  templates.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct A
{
    static int value;
};
int A::value = 0;

struct B{};

template <typename T>
int foo(decltype(T::value)*)
{
    cout << "has value" << endl;
    return 0;
}

template <typename T>
int foo(...)
{
    cout << "no value"<< endl;
    return 1;
}

} // === compiling unit namespace end

void sfinae_templates_main()
{
    cout << foo<A>(nullptr) << endl;
    cout << foo<B>(nullptr) << endl;
}
