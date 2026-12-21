// uuid: 03064be2-dd29-4ca9-a689-33b276868d67

//
//  findInMap.cpp
//  testcpp2
//
//  Created by hua fan on 2023-09-12.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void findInMap()
{
    map<int,int> m{{1,11},{2,22}};

    auto it = m.find(13);

    int n = it==m.end()?-1: it->second;

    cout << n << endl;

    printc(m);
}

} // === compiling unit namespace end

void findInMap_main()
{
}
