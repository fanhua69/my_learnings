// uuid: 62fcbf95-7216-41ac-a0b7-47b08bd802a8

//
//  bitfield.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-31.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct alignas(4) test
{
    unsigned int a : 2 = 10;
};

} // === compiling unit namespace end

void bitfield_main()
{
    cout << sizeof(test) << endl;
}
