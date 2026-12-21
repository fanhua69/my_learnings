// uuid: 5c917182-534d-4b4c-9d46-29ad96afd33d

//
//  index_squence_cpp.cpp
//  testcpp3
//
//  Created by hua fan on 2024-03-30.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
int  PrintArg(const T& t)
{
    cout << t << " , ";
    return 1;
}

template <typename ...Args>
void ShowList(Args... args)
{
     auto v = {(PrintArg(args),0)...};
    for (auto a : v)
    {
        cout << a << endl;
    }
}

} // === compiling unit namespace end

void index_squence_cpp_main()
{
    ShowList(1, 'x', 1.1, string("hello world"), "asdf", 2, 4 );
    cout << endl;
    ShowList(1,2,3,4,5,6,7,8);
    cout << endl;
}
