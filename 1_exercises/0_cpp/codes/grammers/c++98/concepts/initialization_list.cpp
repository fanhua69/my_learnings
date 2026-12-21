// uuid: d8e6f9fd-93fb-4f8e-8b8c-f938ce467d61

//
//  initialization_list.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-28.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class fooi
{
    public:
        fooi(int a, int b, int c)
        {
        }
};

} // === compiling unit namespace end

void initialization_list_main()
{
    fooi a({1,2,3});
    fooi a2 = {1,2,3};
    fooi a3 {1,2,3};

    vector<int> a4 {1,3,34};
    vector<int> a5 = {1,2,3};
    vector<int> a6({1,2,3});
}
