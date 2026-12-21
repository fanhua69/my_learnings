// uuid: 0f57c72b-fa27-4f64-bb7a-a8cdb3802c90

//
//  constexpr_c17.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-24.
//

// https://github.com/0voice/cpp_new_features/blob/main/%E6%80%BB%E7%BB%93%E5%BD%92%E7%BA%B3%EF%BC%9AC%2B%2B17%E6%96%B0%E7%89%B9%E6%80%A7.md

#include "headers.h"

namespace // === compiling unit namespace start
{

template <bool ok>
constexpr void foo()
{
    if constexpr (ok == true)
    {
        cout << "OK " << endl;
    }
    else
    {
        cout << "NOT OK " << endl;
    }
}

} // === compiling unit namespace end

void constexpr_c17_main()
{
    foo<true> ();
    foo<false> ();
    foo<1>();
}
