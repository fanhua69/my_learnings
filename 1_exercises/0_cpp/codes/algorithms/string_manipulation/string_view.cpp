// uuid: f81eaff6-cdb5-49c1-8bae-d24f2475326f

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void string_view_main()
{
    std::string s = "Hello World";
    std::string_view c(s);
    c = c.substr(1);
    cout << c << endl;
}
