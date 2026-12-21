// uuid: ef1741d2-c5d3-4adb-99f0-f0ba1acda9f8

//
//  constpointer.cpp
//  testcpp2
//
//  Created by hua fan on 2023-08-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void pointertest()
{
    int i= 0;
    int * const p = &i;

    *p = 2;

    cout << i << endl;

    const int a = 3;
    const int *p2 = &a;
}

} // === compiling unit namespace end

void constpointer_main()
{
}
