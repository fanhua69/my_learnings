// uuid: d8438a50-2f68-4b07-96b3-9cec937bbb53

//
//  deque2.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-19.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void deque3_main()
{
    std::deque<int> q;
    std::queue<int> r;

    q.push_front(1);
    q.push_back(2);
    q.emplace_front(3);
    q.emplace_back(4);

    std::sort(q.begin(), q.end());

    auto it = std::find(q.begin(), q.end(), 11232);
    if(it != q.end())
        cout << *it << endl;
    else
        printc("Not found");

    auto n = std::count(q.begin(), q.end(), 2);
    cout << n << endl;

    std::copy_backward(q.begin(), q.begin() + 3, q.end());
}
