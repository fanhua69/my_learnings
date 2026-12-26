// uuid: 0b3682e8-d5b1-4af9-9d16-03b1229d8fab

#include "headers.h"

#include <variant> //

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void variant_init_main()
{
    std::variant<int,double, std::string> value{43};
    cout << std::get<0>(value) << '\n';
    cout << std::get<int>(value) << '\n';

    std::variant<int, double, std::string> value2{3.14};
    cout << std::get<double>(value2) << '\n';

    std::variant<int, double, std::string> value3{"SDATA"};
    cout << std::get<string>(value3) << '\n';
    cout << std::get<2>(value3) << '\n';
    try {
        cout << std::get<int>(value3) << '\n';
    }
    catch (std::bad_variant_access &e)
    {
        cout << e.what() << endl;
    }

    std::variant<int,int,double> v4{std::in_place_index<1>, 1};
    cout << get<1>(v4) << '\n';
}

// [5.1.7.3 std variant 的基本操作](@tb:4388200f-c9d0-4a2d-a322-c33b7dc8690c:39)