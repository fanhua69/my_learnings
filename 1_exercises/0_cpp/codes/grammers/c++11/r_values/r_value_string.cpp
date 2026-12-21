// uuid: 11be4b2b-423a-49fb-8f4a-677cbe8af145

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void r_value_string_main()
{
    std::string s = "hello world";
    auto s2 = std::move(s);
    cout << s << endl;
}
