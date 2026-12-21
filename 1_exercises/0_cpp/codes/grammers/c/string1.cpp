// uuid: c6345a05-8595-4b8f-8d7e-13db6b778401

//
//  string1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-22.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int *fp()
{
    return nullptr;
}

} // === compiling unit namespace end

void string1_main()
{
    cout << fp() << endl;
}
