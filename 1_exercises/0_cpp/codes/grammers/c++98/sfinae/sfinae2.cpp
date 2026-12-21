// uuid: 3ff5288a-efc1-4df1-addf-12e95385a246

//
//  sfinae2.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template<typename T>
auto foo(T t) ->enable_if_t<!is_integral_v<T>, void>
{
    cout << "is not integral" << endl;
    return;
}

template <typename T>
auto foo(T t) -> enable_if_t<is_integral_v<T>, void>
{
    cout << "int " << endl;
    return ;
}

} // === compiling unit namespace end

void sfinae2_main()
{
    foo(1);
    foo(1.3);
}
