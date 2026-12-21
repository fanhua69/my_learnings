// uuid: f998397a-a99c-4da6-b9d1-12218be9f12d

//
//  variadicTemplate.cpp
//  testcpp2
//
//  Created by hua fan on 2023-11-10.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <class ... Args>
auto adds(Args ... args)
{
    ( cout << ... << args ) << endl;
    cout << sizeof...(args) << endl;
}

auto f(auto ... args)
{
    return (... - args);
}

// binary left fold:
template<typename ... Ts>
auto f2(int num, Ts... args)
{
    return (args - ... - num);
}

// binary right fold:
template<typename ... Ts>
auto f3(int num, Ts... args)
{
    return (num - ... - args);
}

} // === compiling unit namespace end

void variadic_template_variadicTemplate_main()
{
     adds(1,2,3,5);
     cout << f2(4,5, 6) << endl;
}
