// uuid: d597cb15-cb8a-4e77-acc0-1f733c7a7f49

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void std_variant_npos_main()
{
    std::variant <int, string> value ;
    if(value.index() == std::variant_npos)
    {
        cout << " NO active alternative\n";
    }
    else
    {
        std::visit([](const auto &v){ std::cout << v << '\n';}, value);
    }
}
