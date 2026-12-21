// uuid: 70d1d808-9afe-4030-9195-5480cd52e235

//
//  stringview1.cpp
//  testcpp2
//
//  Created by hua fan on 2023-11-10.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void string_stringview1_main()
{
    std::string s = "hello world";
    std::string_view v{s};
    s[4] = 'H';
    cout << v << endl;
    cout << s << endl;

    string_view v2 = v.substr(1,2);
    cout << v2 << endl;
    cout << s << endl;
}

