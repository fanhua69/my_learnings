// uuid: 0db5f2a6-63ec-47e7-970d-a05a458c3c00

//
//  any.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-08.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void any_main()
{
    any a = 123;
    cout << any_cast<int>(a) << endl;

    if(int p = std::any_cast<int>(a))
    {
        cout << p << endl;
    }

    try {
        string s = std::any_cast<string>(a);
        cout << s << endl;
    } catch (const std::bad_any_cast & e) {
        std::cerr << "Type mismatch: " << e.what() << "\n";
    }
    a.reset();
    if(!a.has_value())
    {
        cout << "no value" << endl;
    }
}
