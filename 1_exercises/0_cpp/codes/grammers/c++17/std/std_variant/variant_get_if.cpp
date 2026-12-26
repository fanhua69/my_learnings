// uuid: c96f2af9-0b58-4b45-bead-d817470844ce

#include "headers.h"

#include <variant> //

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void variant_get_if_main()
{
    std::variant<int, double, string> v{1.23};

    if(auto p = get_if<double>(&v))
    {
        cout << *p << '\n';
    }
    else
    {
        cout << "not a double" << '\n';
    }
}
