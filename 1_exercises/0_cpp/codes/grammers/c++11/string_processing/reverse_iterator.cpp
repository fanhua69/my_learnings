// uuid: 8dcedc82-0530-48c8-b5ee-5df6ee030543

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void reverse_iterator_main()
{
    std::string s = "abcdef";
    auto s2 = std::string(s.rbegin(), s.rend());
    auto s3 = std::string(s.rbegin(), s.rend());
    cout << s2 << endl;
}
