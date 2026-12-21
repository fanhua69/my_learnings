// uuid: b86e758a-51dd-4442-993f-ca244e74b9e6

//
//  active_object_pattern4.cpp
//  testcpp3
//
//  Created by hua fan on 2025-05-30.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class ActiveQueue4
{
private:
    std::queue<std::packaged_task<void()>> m_taskQueue;

public:
    void enqueue(std::packaged_task<void()> task)
    {
        m_taskQueue.push(std::move(task));
    }

    std::optional<std::packaged_task<void()>> dequeue()
    {
        if(!m_taskQueue.empty())
        {
            std::packaged_task<void()> t = std::move(m_taskQueue.front());
            m_taskQueue.pop();
            return t;
        }
        return std::nullopt;
    }
};

class ActiveObject4
{
    ActiveQueue4 m_activeQueue;
    std::thread m_thread;

public:
    ActiveObject4()
    {
        m_thread = std::thread(std::bind(&ActiveObject4::work, this));
    }

    ~ActiveObject4()
    {
        if(m_thread.joinable())
        {
            m_thread.join();
        }
    }

    void work()
    {
        while(true)
        {
            std::optional<std::packaged_task<void()>> f = m_activeQueue.dequeue();
            if(f!=std::nullopt && f->valid())
            {
                f.value()();
            }
            break;
        }
    }

    template <typename T, typename ... Args>
    void addTask(T &&func, Args ... args)
    {
        auto bindedFunc = std::bind(std::forward<T>(func), std::forward<Args>(args)...);
        std::packaged_task<void()> t(bindedFunc);
        m_activeQueue.enqueue(std::move(t));
    }
};

} // === compiling unit namespace end

void active_object_pattern4_main()
{
    ActiveObject4 ao;
    ao.addTask([](int i, int j){cout <<"working..." << endl; return i+j;}, 1,2);

    int a[5]={1,2,3,4,5};
    int *ptr=(int *)(&a+1);
    printf("%d\n", *ptr);
    printf("%d\n", *(a+1));

    printf("%d,%d",*(a+1),*(ptr-1));
}

