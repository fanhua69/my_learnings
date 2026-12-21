// uuid: 431c6a85-829f-46ae-9bf0-3f28470db7aa

//
//  semaphore2.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-02.
//

//#include <chrono>

#include "headers.h"

namespace // === compiling unit namespace start
{

std::counting_semaphore<5> sem(3);

void worker(int id) {
    sem.acquire();
    cout << "Thread " << id << " acquired\n";
    this_thread::sleep_for(1s);
    sem.release();
}

class ttt
{
public:
    inline static int n = 0;
};

} // === compiling unit namespace end

 // int ttt:n = 1; cause redefinition

void semaphore2_main()
{
    try {
        sem.release(10); // 超过 N

        sem.release();
        sem.release();
        sem.release();
        sem.release();
        sem.release();
        cout << "release(10) done\n";
    } catch (...) {
        cout << "Exception!\n";
    }

    vector<thread> ts;
    for (int i = 0; i < 10; i++) { // 10 线程抢 5 个资源
        ts.emplace_back(worker, i);
    }
    for (auto& t : ts) t.join();
}
