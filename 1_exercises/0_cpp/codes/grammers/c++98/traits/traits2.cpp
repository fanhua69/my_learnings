// uuid: ece4c7d6-83bc-4454-92d9-249625dc3d2c

//
//  traits2.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-09.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
void printTypeInfo() {
    if constexpr(std::is_integral_v<T>)
        cout << "Integral type" << endl;
    else if constexpr(std::is_floating_point_v<T>)
        cout << "Floating point " << endl;
    else
        cout << "other type" << endl;
}

} // === compiling unit namespace end

void traits2_main()
{
    printTypeInfo<int>();
    printTypeInfo<double>();
    printTypeInfo<float>();
    printTypeInfo<string>();
}
