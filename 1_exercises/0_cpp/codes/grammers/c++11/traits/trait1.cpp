// uuid: 603894f5-8f4e-4e3c-b545-a8c055791cd4

//
//  trait1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-21.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
typename enable_if<is_integral_v<T>, void>::type
foo (T x)
{
    cout << "is integral :" <<  x<< endl;
}

template <typename T>
typename enable_if<is_floating_point<T>::value,void>::type
foo (T x)
{
    cout << " is float:" << x << endl;
}

} // === compiling unit namespace end

void trait1_main()
{
    foo(1);
    foo(1.23);
}
