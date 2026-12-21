// uuid: 5c1d6e30-537b-4913-9df2-55be516fb5d3

//
//  requires.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-13.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template<class T>
concept Check = requires
{
    T().clear();
};

template <typename T>
static void print(T t) requires std::is_integral_v<T>
{
    cout << t << endl;
}

template <Check T>
struct G{};

} // === compiling unit namespace end

void requires_main()
{
    G<std::vector<char>> x;
    G<std::string> y;

    string z("dsafdsafsd");
    cout << z << endl;
    z.clear();
    cout << z << endl;
}
