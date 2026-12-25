// uuid: 5edc9e20-6f56-407b-80e0-7bbaa989391d

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void string_transform_main()
{
    string s = "abcdedf";
    std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c) {
        return static_cast<char>(std::toupper(c));
    });

    cout << s ;
}
