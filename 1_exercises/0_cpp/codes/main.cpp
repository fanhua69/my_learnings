// uuid: f2e7853e-1688-4e95-bca8-678fffcdc84a

//
//  main.cpp
//
//  Created by hua fan on 2025-11-27.

#include "headers.h"

// === scp declarations start
void exception_not_caught_main();
// === scp declarations end

int main(int argc, const char * argv[])
{
    TimerClock timer;
    print_thick_line();
    cout << "Start Time: " << timer.start_time_str();
    print_thin_line();

    exception_not_caught_main();

    cout << endl;
    print_thin_line();
    cout << "End  Time :" << timer.now_time_str();
    cout << "Cost Time :" << timer.get_milliseconds() << " ms" << endl;
    print_thick_line();
    return 0;
}
