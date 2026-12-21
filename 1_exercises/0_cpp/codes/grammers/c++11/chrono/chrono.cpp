// uuid: 7e586151-d95a-475a-a4fc-b6cedffbffd0

//
//  chrono.cpp
//  testcpp2
//
//  Created by hua fan on 2023-08-18.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void chrono_main()
{
    TimerClock TC;
    int sum = 0;

    for (int i = 0; i < 10; i++)
    {
        for( int j = 0; j < 100; j++)
        {
            sum*=2;
            cout << sum << endl;
        }
    }

    double tms = TC.get_milliseconds();
    double tus = TC.get_micro_seconds();
    cout << "cost time : " << tms << " ms " << endl;
    cout << "cost time : " << tus << " us " << endl;
}

