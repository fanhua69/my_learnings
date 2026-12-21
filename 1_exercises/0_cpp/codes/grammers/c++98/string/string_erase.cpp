// uuid: f67add7a-b026-45f1-888d-5512d3f954ef

//
//  string_erase.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-19.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void string_erase_main()
{
    string s="1234567";
    s.erase(1,3);
    printc(s);

    int a = 1;
    a = a++;
    cout << a << endl;

    a = 1;
    int b = a+++a;
    cout << b << endl;
}
