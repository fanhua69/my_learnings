// uuid: 73760296-3afd-4b9c-94b5-2af83dea7efc

//
//  functions.cpp
//  testcpp3
//
//  Created by hua fan on 2025-07-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct AddOne
{
    int operator()(int x) const
    {
        return x + 1;
    }

    int test(int x)
    {
        return x + 1;
    }
};

struct Foo
{
    Foo(int num) : num_(num)
    {}

    int add(int i) const
    {
        return num_+i;
    }
    int num_;
};

int addfunction(int x)
{
    return x + 2;
}

} // === compiling unit namespace end

void declvalue_functions_main()
{
    // 1 . lambda
    std::function<int(int)> f = [](int x ){return x + 1;};

    printc(f(10));

    // 2. Function pointer:
    std::function<int(int)> f2 = addfunction;
    printc(f2(11));

    // 3. functor:

    std::function<int(int)> f3 = AddOne();
    AddOne a;
    std::function<int(int)> f31 = a;
    printc(a(123));

    // 4. Result of std::bind
    auto b = std::bind(addfunction, 133);
    printc(b());
    printc(b(231));

    std::function<int()> f4 = b;
    printc(f4());

    // 5. class function with bind:
    AddOne o;
    std::function<int(int)> f5 = std::bind(&AddOne::test, o, std::placeholders::_1);
    printc(f5(111));

    std::function<int(int)> f6 = std::bind(&AddOne::test, ref(o), std::placeholders::_1);
    printc(f6(11));

    std::function<int(int)> f7 = std::bind(&AddOne::test, &o, std::placeholders::_1);
    printc(f7(11));

    // 5.1 store a call to a member function
    std::function<int(const Foo&, int)> f71 = &Foo::add;
    const Foo foo(3);
    printc(f71(foo, 1));
    printc(f71(3, 1));

    // 6. Capture - less lambda as function pointer:
    auto l = [](int x){return x + 1;};
    int(*fp)(int) = l;
    printc(fp(122));
    printc((*fp)(122));
    std::function<int(int)> f8 = fp;
    printc(f8(122));
}
