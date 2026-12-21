// uuid: cf3d6fa1-94f1-4757-956f-bff31da143a9

//
//  random1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-01.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void random1_main()
{
    std::random_device rd;
    cout << rd() << endl;
    cout << rd() << endl;
    cout << rd() << endl;

    std::mt19937 rng(rd());
    std::uniform_int_distribution<int> dist(1,10);
    for(int i = 0; i < 5; ++i)
    {
        cout << dist(rd) << endl;
    }
}
