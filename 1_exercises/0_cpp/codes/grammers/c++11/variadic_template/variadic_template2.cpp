// uuid: 0c0b7857-7578-4b25-a2ec-5a4554282bbd

//
//  variadic_template2.cpp
//  cppexer5
//
//  Created by hua fan on 2026-11-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template<class ... Args>
auto sum_me(Args&& ... args)
{
    return (std::forward<Args>(args) + ...);
}

} // === compiling unit namespace end

void variadic_template2_main()
{
    auto s = sum_me(1,2,3,4,5);
    cout << s << endl;
}
