// uuid: 7dd76351-12ed-4efd-b602-fff1c2fa4e6f

//
//  right_value.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-31.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void inc(int &&v)
{
    v++;
}

} // === compiling unit namespace end

void right_value_main()
{
    const int &a = std::move(1);
    int s = 1;
    cout << "before: s : " << s << endl;
    inc(std::move(10));
    cout << s << endl;
}
