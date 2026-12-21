// uuid: 5714ab20-1999-4d20-b407-afeb9c9ac93c

//
//  fold_expression_average.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-29.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename R, typename ...Args>
R average(Args... args)
{
    R N = sizeof...(args);
    cout << "size: " << N << endl;
    cout << typeid(N).name() <<endl;
    return (args + ...) / N;
}

} // === compiling unit namespace end

void fold_expression_average_main()
{
    cout << std::defaultfloat << std::setprecision(3) << average<double>(1,2,3,4,5,6,7.7) << endl;
}
