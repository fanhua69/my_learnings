// uuid: 8ecf08d7-384f-4290-98fd-e26018936283

//
//  template1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-07.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
T testadd(T a, T b)
{
    return a + b;
}

template int testadd<int>(int,int);

} // === compiling unit namespace end

//template double add<double>(double,double);

void template1_main()
{
}
