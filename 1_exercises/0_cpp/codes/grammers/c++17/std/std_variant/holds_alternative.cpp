// uuid: a2b6ecd7-6d36-49af-b60e-693684dd8d47

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void holds_alternative_main()
{
    std::variant<int,string> v {"aaa"};
    if(std::holds_alternative<string>(v))
    {
        cout << std::get<string> (v) <<'\n';
    }
}
