// uuid: 3b7297e3-476a-4540-9395-9e7b7dafb9b9

//
//  func_template.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-17.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T, typename U = int, U N = 0>
struct FooFunc
{
};

template <typename T = int>
void func(T a)
{
    cout << a << endl;
}

} // === compiling unit namespace end

void func_template_main()
{
    func(11123);
}
