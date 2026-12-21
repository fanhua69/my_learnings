// uuid: 3a95d6ca-1643-4179-aac6-5910cd67da6b

//
//  range_2.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-18.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template<typename T>
struct range_t : private T
{
    using T::begin, T::end;
};

static_assert(std::ranges::range<range_t<std::vector<int>>>);

template<typename T>
struct scalar_t
{
    T t {}; /* no begin/end */
};

static_assert(not std::ranges::range<scalar_t<int>>);

} // === compiling unit namespace end

void range_2_main()
{
    range_t<std::vector<int>> r;
    if constexpr (std::ranges::range<decltype(r)>)
        std::cout << "r is a range\n";

    scalar_t<int> s;
    if constexpr (std::ranges::range<std::vector<int>>)
        std::cout << "s is not a range\n";
}
