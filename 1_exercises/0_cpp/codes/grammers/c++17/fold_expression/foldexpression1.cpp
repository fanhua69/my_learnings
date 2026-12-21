// uuid: b594b20d-46e5-48d1-b10c-d89707e17cfb

//
//  foldexpression1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-06-26.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename ... Args>
void test (Args... args)
{
    ((printf("%d ", args)), ...);
    cout << endl;
    cout << (... + args) << endl;
    cout << (args + ...) << endl;
}

} // === compiling unit namespace end

void foldexpression1_main()
{
    test(1,2,3,4,5);
}
