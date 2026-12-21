// uuid: 4bdba9af-d8d0-4552-97bd-df83ab189d54

//
//  time_t_test.cpp
//  testcpp2
//
//  Created by hua fan on 2023-08-21.
//

#include "headers.h"

#define __STDC_WANT_LIB_EXT1__ 1

namespace // === compiling unit namespace start
{

void time_t_test()
{
    time_t a;
    time(&a);

    cout << ctime(&a) << endl;

    for(int i = 0; i< 2009119999; i++)
    {
        int a = 12*123*23;
    }

    time_t b;
    time(&b);
    cout << "seconds: " << b - a << endl;
}

} // === compiling unit namespace end

void time_t_test_main()
{
}
