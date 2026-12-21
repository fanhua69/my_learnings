// uuid: fa3fd8f5-c0a5-43f1-9ae2-6edfc532dc10

#include "headers.h"

namespace // === compiling unit namespace start
{

    std::timed_mutex mtx;

    void worker()
    {
        mtx.lock();
        cout << "working " << endl;
        mtx.unlock();
    }

    // 2. try_lock
    void worker2()
    {
        if(mtx.try_lock())
        {
            cout << " workinig 2" << endl;
            mtx.unlock();
        }
        else
        {
            cout << "not got locked" << endl;
        }
    }

    // 3. try_lock_for:
    void worker3()
    {
        std::chrono::duration<int, std::milli> t2(20);
        if(mtx.try_lock_for(t2))
        {
            cout << "worker 3 is working " << endl;
            mtx.unlock();
        }
    }

    // 4. try_lock_until:
    void worker4()
    {
        using namespace std::chrono_literals;
        auto t = 10ms;
        auto t2 = std::chrono::milliseconds(10);

        if(mtx.try_lock_until(std::chrono::steady_clock::now() + 120ms))
        {
            cout << "worker4 is working " << endl;
        }
    }

    // 5. std::defer_lock
    void worker5()
    {
        using namespace std::chrono;
        std::unique_lock<std::timed_mutex> lock(mtx, std::defer_lock);

        // std::defer_lock 是 C++11 引入的一个锁定策略标签（Locking Strategy Tag）。
        // std::unique_lock 一共有三种常用的构造策略标签：
        // 1. std::defer_lock
        // 2. std::try_to_lock
        // 3. std::adopt_lock

        if(lock.try_lock_for(milliseconds(100)))
        {
            cout << "Lock acquired " << '\n';
        }
        else
        {
            cout <<  " worker 5 time out" << '\n';
        }
    }

} // === compiling unit namespace end

void timed_mutex_main()
{
    jthread j(worker);
    jthread j2(worker2);
    jthread j3(worker3);
    jthread j4(worker4);
}
