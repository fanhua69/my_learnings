// uuid: e62f3443-8d02-4a74-af4b-f48fbdf7122a

//
//  for.cpp
//  testcpp2
//
//  Created by hua fan on 2023-08-31.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void for_main()
{
    vector<int> v{1,2,3,4,5};
    for(int i =0; i<v.size(); i++)
    {
        cout << v[i] << endl;
        v.insert(v.end(), i*2);
    }
}

