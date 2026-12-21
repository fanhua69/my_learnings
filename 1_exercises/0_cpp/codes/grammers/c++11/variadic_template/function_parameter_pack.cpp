// uuid: bb06fdf7-e925-4ad8-b21e-a136ba087755

//
//  function_parameter_pack.cpp
//  cppexer5
//
//  Created by hua fan on 2026-11-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename... Args>
auto function_name(Args...args)
{
    std::size_t n = sizeof...(args);
    std::size_t i = 0;
    ((cout << args << (++i < n ?  ", " : "\n"  )), ...);
}

template<typename First, typename... Rest, typename Last>
auto function_name2(First a, Rest... rest, Last last)
{
    cout << a;
    ((cout << ", " << rest), ...);
    cout << endl;
    cout << "size of rest:" << sizeof...(rest) << endl;
    cout << "Last:" << last << endl;
}

} // === compiling unit namespace end

void function_parameter_pack_main()
{
    function_name (1,2,3,4,5);
    function_name();
    //function_name2<int,int,int,const char *>(1,2,4,"adsds      ");
    function_name2<int, int, int>(1, 2, 3, "adsds...");
}
