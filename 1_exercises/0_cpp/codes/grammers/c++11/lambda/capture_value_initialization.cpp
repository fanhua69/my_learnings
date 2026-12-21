// uuid: f05e2ad0-6e69-4b1c-9a85-73c04a99c1e4

//
//  capture_value_initialization.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-29.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void capture_value_initialization_main()
{
    auto im = std::make_unique<int>(10);

    auto calc = [n = 10, im = std::move(im)] ( auto p){ return p * n * *im;};

    cout << calc(112) << endl;

    std::type_index a = typeid(int);
    cout << a.name() << endl;
    cout << a.hash_code() << endl;
}
