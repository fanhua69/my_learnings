// uuid: 7a3cac92-98b0-4b18-98c1-a95bb1c81171

//
//  packeged_task.cpp
//  testcpp3
//
//  Created by hua fan on 2024-05-04.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int threadF()
{
    int n;
    cin >> n ;
    return n;
}

void thread2(std::future<int> f)
{
    if(f.valid())
    {
        cout << "Thread 2 : " << f.get() << endl;
    }
}

void thread1(packaged_task<int()> t)
{
    t();
}

} // === compiling unit namespace end

void packeged_task_main()
{
    std::packaged_task<int()> t(threadF);
    std::future<int> f = t.get_future();

    std::thread t2(thread2, std::move(f));
    std::thread t1(thread1, std::move(t));

    t2.join();
    t1.join();
}
