// uuid: cb03651d-f37c-4b7a-952a-92578055d38e

//
//  declvalue.cpp
//  testcpp3
//
//  Created by hua fan on 2025-11-22.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct X {
    X(){};
    X(const X&) = delete;
    X(X&& ) = delete;
    ~X() { cout << "X is destructed" << endl;}
    int foo() const &&
    {
        return 42;
    }
};

} // === compiling unit namespace end

void declvalue_main()
{
    X x;
    cout << typeid(decltype(declval<X>().foo())).name() << endl;
}
