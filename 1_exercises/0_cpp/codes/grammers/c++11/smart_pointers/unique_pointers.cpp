// uuid: 25aa5af2-275c-4618-bb96-c8a3568a948c

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void unique_pointers_main()
{
    struct test2
    {
        int test(int a) { return a + 100;}
    };

    // movable :
    auto p = std::make_unique<test2>();
    cout << p->test(100) << endl;
    cout << std::invoke(&test2::test, p, 200) << endl;

    //
    string s="hello";
    string s2 = std::move(s);
    cout << s2 << endl;
    cout << "s:" << s << ";" << endl;

    auto p2 = std::move(p);
    cout << p->test(100) << endl;
    cout << p2->test(200) << endl;

    // not copiable:
    //auto p3 = p;
    // cout << p3->test(300)<< endl;  //error: call to implicitly-deleted copy constructor of 'unique_ptr<test2>'
}
