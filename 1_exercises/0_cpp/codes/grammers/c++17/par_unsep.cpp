// uuid: 679ed959-1421-4c1c-a223-dd89c33e6469

//
//  par_unsep.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-15.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void par_unsep_main()
{
    vector<int> v{1,2,3,4,5,6};
    for_each(v.begin(), v.end(), [](auto &a){cout << a << endl;});
}
