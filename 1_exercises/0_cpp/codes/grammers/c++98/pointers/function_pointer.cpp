// uuid: 0030ddcc-0e16-4e2c-9949-c1a4a228a060

//
//  function_pointer.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-03.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class test
{
public:
    test(){
        cout << "test construcgor " << endl;
    }
    ~test()
    {
        cout << "test destructor" << endl;
    }

    void show(int n)
    {
        cout << n << endl;
    }

    int operator()(int a, int b){return a + b;}
};

} // === compiling unit namespace end

void function_pointer_main()
{
    test b;
    test a = test();
    auto bf = std::bind(&test::show, &a, std::placeholders::_1);
    bf(123);

    std::function<int(int,int)> f = test{};

    auto f2 = f;

    cout << "Functor:" << f(1,2) << endl;
    cout << f2(3,5) << endl;
}
