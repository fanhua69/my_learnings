// uuid: b23d36bd-ac27-498f-a7ab-59fa42a12281

//
//  fold_expression_2.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-09.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename... Args>
auto sum(Args... args)
{
    return (args + ...);
}

} // === compiling unit namespace end

void fold_expression_2_main()
{
    cout << sum(1,2,3)<< endl;
}
