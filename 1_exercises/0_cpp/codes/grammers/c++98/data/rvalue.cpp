// uuid: 50b282d9-bb58-4b00-8a9d-365a8e4618cf

//
//  rvalue.cpp
//  testcpp2
//
//  Created by hua fan on 2023-11-11.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

string getName()
{
    return "aaaa";
}

} // === compiling unit namespace end

void rvalue_main()
{
    string &&s = getName();
    s = "sdafs";

    string &&s2 =  getName();

    string *p = &s;
    cout << p << endl;
    cout << *p << endl;
    s[1]='b';
    cout << *p << endl;
    cout << &s2 << endl;
    *p = "asdf";
    cout <<*p << endl;
    cout << s << endl;
}
