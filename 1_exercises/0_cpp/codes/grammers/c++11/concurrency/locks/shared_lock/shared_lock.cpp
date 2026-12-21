// uuid: 9e912833-530b-492e-b95b-d744e7cc7666

//
//  shared_lock.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-01.
//

#include "headers.h"

#include <shared_mutex> //

namespace // === compiling unit namespace start
{

std::shared_mutex mutex_;  // since c++17
std::mutex mutex_screen;
std::condition_variable cond;
std::mutex mutex_data;

std::atomic_int g_rw = 1;

int value_ = 2;
std::atomic<int> thread_read = 1;

unsigned int read(int t)
{
    std::shared_lock<std::shared_mutex> lock(mutex_);
    return value_;
}

void read_thread(int threadnum)
{
    while(true)
    {
        if(g_rw == 0)
        {
            if(thread_read == threadnum)
            {
                unsigned int r = read(threadnum);
                std::lock_guard<std::mutex> g(mutex_screen);
                cout << "Thread : " << threadnum << ", " << value_ << endl;

                if( r > 99)
                {
                    break;
                }
                thread_read ++;
                if(thread_read >4 )
                {
                    thread_read = 1;
                    g_rw = 1;
                }
            }
        }
    }
}

void write()
{
    while(true)
    {
        if(g_rw == 1)
        {
            std::unique_lock<std::shared_mutex> lock(mutex_);
            value_++;

            std::lock_guard<std::mutex> g(mutex_screen);
            cout << "Write: " << value_ << endl;
            g_rw = 0;
        }

        if(value_ == 100)
            break;
    }
}

} // === compiling unit namespace end

void shared_lock_main()
{
}
