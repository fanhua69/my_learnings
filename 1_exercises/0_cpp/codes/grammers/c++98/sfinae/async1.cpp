// uuid: 244b864d-759f-4ea6-9784-d16349478863

//
//  async1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int worker(int n)
{
    for(int i = 0; i < n ; i++)
    {
        cout << i << endl;
    }
    return n * 100;
}

} // === compiling unit namespace end

void sfinae_async1_main()
{
    std::future<int> f = std::async(std::launch::async, worker, 10);
    cout <<  f.get() << endl;
}
