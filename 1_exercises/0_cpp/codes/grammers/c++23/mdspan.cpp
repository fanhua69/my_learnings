// uuid: 246aa7c9-e63f-47e1-aaa9-586f94ff997e

//
//  mdspan.cpp
//  testcpp3
//
//  Created by hua fan on 2025-11-12.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void mdspan_main()
{
    double data[15] = {1,2,3,4,5,6,7,8,9,10};
    std::mdspan<double, std::dextents<size_t, 3>> md(data, 1,3,5);
    cout << md.extent(0) << endl;
    cout << md.rank() << endl;
}

