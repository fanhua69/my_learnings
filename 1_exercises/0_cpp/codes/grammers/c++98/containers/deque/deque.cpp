// uuid: bc568e27-8fd2-4ab6-bc08-78de80330cb7

//
//  deque.cpp
//  testcpp2
//
//  Created by hua fan on 2023-09-07.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void print_container(std::string_view       comment,
                    const std::deque<char> &c)
{
    std::cout << comment << "{";

    for(char x : c)
        std::cout << x << ' ';

    std::cout << "}\n";
}

} // === compiling unit namespace end

void deque_main()
{
    std::deque<char> cnt(10);

    std::iota(cnt.begin(), cnt.end(), '0');
}

