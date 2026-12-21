// uuid: 908974fc-3b8b-4db6-9aed-6ba075a0fbad

//
//  stop_token.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-08.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <integral T>
T sum(T a, T b)
{
    return a + b;
}

} // === compiling unit namespace end

void stop_token_main()
{
    cout << sum(1,2) << endl;
}
