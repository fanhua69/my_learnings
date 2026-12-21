// uuid: 8ae0814f-f9ec-4083-a77d-1e643296a1e1

//
//  stackInil.cpp
//  testcpp2
//
//  Created by hua fan on 2023-09-07.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void stackInit()
{
    std::vector<int> v(10,-1);

    std::stack<int,vector<int>> myStack(v);
    myStack.push(1);
    myStack.push(2);

    printc(myStack);
}

} // === compiling unit namespace end

void stackInil_main()
{
}
