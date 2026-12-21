// uuid: bb00f580-d4a1-4186-a0ec-e1b133474167

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void shared_pointers_main()
{
    auto p = std::make_shared<int>(100);
    cout << *p << endl;

    struct test
    {
        int b = 100;
        auto t(int a ) {
            return a * 10 + b;
        };
    };
    auto p2 = std::make_shared<test>();
    cout << p2->t(1111) << endl;
    auto p3 = p2;
    cout << p3->t(2222) << endl;
    auto p4 = std::move(p3);
    cout << p4->t(3333) << endl;
    cout << "p3:" << p3->t(4444) << endl;
}
