// uuid: 43a12860-9d28-4dd0-93f9-76ea67ca9681

#include "headers.h"

namespace // === compiling unit namespace start
{

std::mutex mu;

void worker(std::promise<int> promise)
{
    promise.set_value(123);
}

} // === compiling unit namespace end

void c__11_async_async1_main()
{
    std::future future = std::async(std::launch::async, [](){return 33;});
    for(int i = 1; i < 10; i++)
    {
        {
            std::lock_guard lk(mu);
            cout << "Thread" << std::this_thread::get_id() <<  "Main:" << i << endl;
        }
        std::this_thread::sleep_for(1ms);
    }

    std::promise<int> p;
    auto f = p.get_future();
    std::future f2 = std::async(worker, std::move(p));

    auto t = f.get();
    cout << t << endl;
}
