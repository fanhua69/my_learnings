// uuid: 1aa16605-ac46-4406-b75a-258b97921473

//
//  unique_pointer.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-05.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

auto f(std::unique_ptr<int> ptr)
{
    *ptr = 32;
    return ptr;  // This is valid since "copy elision"
}

} // === compiling unit namespace end

void unique_pointer_main()
{
    auto ptr = std::make_unique<int>();
    ptr = f(std::move(ptr));  // unique_ptr is not copiable
}
