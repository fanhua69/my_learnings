// uuid: d9325a4f-5644-41db-9878-fca8c543dd9a

//
//  universal_reference.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-30.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

static void bar (int &a)
{
    cout << "left value: " << a << ", type: " << typeid(a).name() << endl;
}

static void bar (int &&a)
{
    cout << "right value: " << a << ", type: " << typeid(a).name() << endl;
}

template <class T>
static void foo(const T& a)
{
    //bar(std::forward<T>(a));
    cout << "left or right value: " << a << ", type: " << typeid(a).name() << endl;
}

} // === compiling unit namespace end

void universal_reference_main()
{
    int a = 10;
    foo(a);

    foo(20);
}
