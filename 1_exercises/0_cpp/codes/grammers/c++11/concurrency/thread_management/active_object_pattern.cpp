// uuid: 73d69e53-2417-437f-8587-ea2c5b63adfa

//
//  ActiveObjectPattern.cpp
//  testcpp3
//
//  Created by hua fan on 2025-05-30.
//

// Activation Queue:

#include "headers.h"

namespace // === compiling unit namespace start
{

class ActivationQueue
{
private:
    std::queue<std::function<void()>> tasks;
    std::mutex mtx;
    std::condition_variable cv;
    bool shutdown = false;

public:
    void enqueue(std::function<void()> task)
    {
        {
            std::lock_guard<std::mutex> lock(mtx);
            tasks.push(task);
        }
        cv.notify_one();
    }

    std::function<void()> dequeue()
    {
        std::unique_lock<std::mutex> lock(mtx);
        cv.wait(lock,
                [&](){
                    return !tasks.empty() || shutdown;
                });

        if(shutdown && tasks.empty())
            return nullptr;

        auto task = tasks.front();
        tasks.pop();
        return task;
    }

    void stop()
    {
        {
            std::lock_guard<std::mutex> lock(mtx);
            shutdown = true;
        }
        cv.notify_all();
    }
};

// Servant:
class Servant
{
public:
    void doWork(int x)
    {
        std::cout << "Doing work with " << x << " in thread " << std::this_thread::get_id() << endl;
    }
};

// Proxy(Active Object)
class ActiveObject
{
private:
    ActivationQueue queue;
    Servant servant;
    std::thread worker;
    std::atomic<bool> running{true};

public:

    ActiveObject()
    {
        worker = std::thread([&]()
                             {
            while(running)
            {
                auto task = queue.dequeue();
                if(task)
                    task();
            }
        });
    }

    ~ActiveObject()
    {
        queue.stop();
        running = false;
        if(worker.joinable())
            worker.join();
    }

    void doWork(int x)
    {
        queue.enqueue([=, this]()
                      {
            servant.doWork(x);
        });
    }
};

} // === compiling unit namespace end

// Test
void thread_management_active_object_pattern_main()
{
    ActiveObject ao;
    for(int i = 0; i < 5; ++i)
    {
        ao.doWork(i);
    }

    std::this_thread::sleep_for(std::chrono::seconds(1));
}

