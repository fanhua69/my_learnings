// uuid: b8b1d7ce-79fa-41a7-9924-e203409eda90

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void target_type_main()
{
    std::function<int(int)> f = [](int  x ) {return x * 2;};
    cout << f.target_type().name() << '\n';

    auto lambda = [](int x) {
        return x * 2;
    };

    std::function<int(int)> f2 = lambda;

    auto *target2 = f2.target<decltype(lambda)>();
    if(target2)
    {
        cout << (*target2)(10) << '\n';
    }
    else
    {
        cout << "no target2 \n";
    }

    auto lambda3 = [](int x) {
        return x * 2;
    };

    std::function<int(int)> f3= lambda3;

    auto* target3 =
        f3.target<decltype(lambda3)>();

    if (target3) {
        std::cout << (*target3)(10) << '\n';
    }
}
