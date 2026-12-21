// uuid: bb028ed3-d7d6-404f-94a5-4589423ebe43

#include "headers.h"

namespace // === compiling unit namespace start
{

static int test(int a, int b)
{
    return a + b;
}

} // === compiling unit namespace end

void invoke_usage_main()
{
    // 1. function:
    cout << std::invoke(test, 1,2) << endl;

    // 2. lambda:
    int data = 134;
    auto lambda = [&data](auto plus) ->int {
        data = 200;
        return data + plus;
    };

    cout << std::invoke(lambda, 120) << endl;
    cout << data << endl;

    // 3. functor , function object:
    struct test
    {
        test(int a): a(a) {}
        int a;
        int operator()(int b)
        {
            return a + b;
        }
    };

    test t(10);
    cout << std::invoke(t, 10 ) << endl;

    // 4. class member:
    struct test2 {
        int test(int a) { return 1000 + a;}
    };

    test2 t2;
    cout << std::invoke(&test2::test, t2, 1234) << endl;
    cout << std::invoke(&test2::test, &t2, 1234) << endl;
}
