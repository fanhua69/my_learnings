// uuid: edd838ee-af37-454b-af27-48bd156894e1

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void priority_queue_exer1_main()
{
    std::priority_queue<int> pq;
    pq.push(40);
    pq.push(10);
    pq.push(50);
    pq.push(20);
    while(!pq.empty())
    {
        cout << "size: " << pq.size() << endl;
        std::cout << pq.top() << endl;
        pq.pop();
    }

    std::priority_queue<int ,vector<int> , std::greater<int>> pqmin;
    pqmin.push(40);
    pqmin.push(10);
    pqmin.push(20);
    pqmin.push(140);
    pqmin.push(1140);
    while(!pqmin.empty())
    {
        cout << pqmin.top() << endl; pqmin.pop();
    }

    struct task {
        int id;
        int priority;
    };

    auto cmp = [](const task&a, const task & b ) {
        return a.priority  < b.priority;
    };

    priority_queue<task, vector<task>, decltype(cmp)> pq3(cmp);
    pq3.push({1,30});
    pq3.push({2,10});
    pq3.push({3,50});

    while(!pq3.empty())
    {
        const auto &t = pq3.top();
        cout << t.id << ", " << t.priority << endl;
        cout << t.id << ',  ' << t.priority << endl;
        pq3.pop();
    }
}
