// uuid: 62003b3d-7a5d-4577-874d-5d2c56f1ac8b

//
//  template_parameter_pack.cpp
//  cppexer5
//
//  Created by hua fan on 2026-11-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <class... Ts>
struct TypeList {
    static constexpr std::size_t size = sizeof...(Ts);
    static constexpr bool all_integral = (std::is_integral_v<Ts> && ...);
    static constexpr bool has_int = (std::is_same_v<Ts, int> || ... );
    template<class T>
    static constexpr bool contains = (std::is_same_v<Ts, T> || ...);
};

} // === compiling unit namespace end

void template_parameter_pack_main()
{
    TypeList<int, double, std::string> t;
    cout << t.size << " , " << t.all_integral << endl;

    cout << t.has_int << endl;
    cout << TypeList<int, std::string, double>::contains<std::string> << endl;
    cout << t.contains<int> << endl;

    using mytypes = TypeList<int, double> ;
    cout << mytypes::contains<int>  << endl;
}
