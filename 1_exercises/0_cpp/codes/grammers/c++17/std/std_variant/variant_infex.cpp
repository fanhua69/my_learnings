// uuid: 093aaa0f-a5ca-44cb-89d9-f6204ddbfa29

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void variant_infex_main()
{
    std::variant<int,string> v{"aaaa"};
    cout << v.index() << '\n';
}
