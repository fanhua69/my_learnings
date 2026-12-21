// uuid: 176a2607-160b-4b4c-bb2a-88c779e029c5

//
//  findstring.cpp
//  testcpp3
//
//  Created by hua fan on 2025-06-30.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void findstring_main()
{
    string s = "abcdefghijklmnopqrstuvwxyz";
    size_t f = 0;
    do{
        auto p4 = s.find_first_of("cdefgh", f);
        if(p4 == string::npos)
            break;

        cout << "p4:" <<  p4 << " --> " << s[p4] << endl;
        f = p4 + 1;
    } while(true);
}
