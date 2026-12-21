// uuid: 565c5874-534b-4f10-adcd-b76b07499d19

//
//  for_loop.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-18.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

string getString()
{
    cout << "Get String : " << endl;
    return "abcde";
}

} // === compiling unit namespace end

void concepts_for_loop_main()
{
    std::list<int> l{1,2,3,4,5};
    std::list<int> l2{6,7,8,9,10};
    auto it = l.end();
    l.splice(it, l2);

    printc(l);
    cout << "over" << endl;
    printc(l2);
}

