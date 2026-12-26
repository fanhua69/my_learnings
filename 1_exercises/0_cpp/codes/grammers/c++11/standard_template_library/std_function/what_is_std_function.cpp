// uuid: ca7f06b0-258d-4113-a07f-7c4c8baaeb60

#include "headers.h"

namespace // === compiling unit namespace start
{

    int add(int a, int b ) {
        return a + b;
    }

    struct multiply {
        int operator () (int a, int b) const {
            return a * b;
        }
    };

} // === compiling unit namespace end

void what_is_std_function_main()
{
    std::function <int(int,int)> f1 = add;

    std::function<int(int,int)> f2 = [] (int a, int b) {
        return a - b;
    };

    std::function<int(int,int)> f3 = multiply{};

    cout << f1(1,2) << '\n';
    cout << f2(2,3) << '\n';
    cout << f3(3,4) << '\n';
}

// [5.1.6.1 std function 是什么](@tb:5e10b447-c97a-4aee-b743-eac9128510f7:73)