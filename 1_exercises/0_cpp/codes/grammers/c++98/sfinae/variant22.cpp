// uuid: a61dd590-1a5f-423c-b2ff-f59fcdf40c33

//
//  variant22.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void variant22_main()
{
    std::variant <int,string> v;
    v = "aaaa";
    v = 1234;

    try{
        int n = std::get<int>(v);
        cout << n << endl;
        int nn  = std::get<0>(v);
        cout << v.index() << endl;
        auto s= std::get<1>(v);

        std::visit([](auto && x){
            cout << x << endl;
        }, v);
    }
    catch (const std::bad_variant_access &e)
    {
        cout << "bad access variant" << endl;
        throw;
    }
    catch(...)
    {
    }
}
