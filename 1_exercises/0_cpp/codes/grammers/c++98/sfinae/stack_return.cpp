// uuid: 21f264bc-02a5-48a2-93c1-a5339dfa5e82

//
//  stack_return.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-30.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

bool isPowerOf2(unsigned int N)
{
    return ((N & N -1) == 0);
}

std::vector<unsigned int > splitN(unsigned int N)
{
    vector<unsigned int> r;
    unsigned int d = 1;
    while(N)
    {
        if(N & 1)
            r.push_back(d);
        N >>= 1;
        d *= 2;
    }
    return r;
}

} // === compiling unit namespace end

void stack_return_main()
{
    auto r = splitN(19);
    for(auto n: r)
        cout << n << endl;

    cout << "Power of 2:" << isPowerOf2(1) << endl;
}

