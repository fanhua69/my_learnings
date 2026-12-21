// uuid: 1e2ac3d4-50c6-43b2-83cf-b623a603cfd1

//
//  structured_binding.cpp
//  testcpp3
//
//  Created by hua fan on 2025-01-03.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void structured_binding_structured_binding_main()
{
    std::map<string, int> mapUsersAge {{"Alex", 45}, {"John", 25}};
    std::map mapCopy{mapUsersAge};

    if(auto [iter, wasAdded] = mapCopy.insert_or_assign("John", 26); !wasAdded)
    {
        cout << iter->first << " reassigned ...\n";
    }

    for(const auto &[key, value] : mapCopy)
    {
        cout << key << ", " << value << '\n';
    }

    int a;
    string b;
    for(std::map<string, int>::iterator it = mapUsersAge.begin(); it != mapUsersAge.end(); ++it)
    {
        std::tie(b, a) = *it;
        cout << b << endl;
        cout << a << endl;
    }
}

