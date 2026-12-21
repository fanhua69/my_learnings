// uuid: b8647cca-6837-488d-8cb1-5036bda81ae9

//
//  concepts11.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
requires std::is_integral_v<T> or std::is_floating_point_v<T>
void foo(T t)
{
}

template <typename T>
concept sortable = requires (T t)
{
    std::sort(t.begin(), t.end());
};

template <sortable T>
void foo2(T t)
{
    std::sort(t.begin(), t.end());
}

} // === compiling unit namespace end

void concepts11_main()
{
}
