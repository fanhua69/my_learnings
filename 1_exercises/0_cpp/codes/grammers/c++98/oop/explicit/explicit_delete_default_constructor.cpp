// uuid: a5eb1db6-4204-45ec-918c-a657bd6a2b2f

//
//  explicit_delete_default_constructor.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-29.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class Magic
{
    public:
        Magic() = default;
        Magic(int m) {};
        Magic& operator = (const Magic &) = delete;
};

} // === compiling unit namespace end

void explicit_delete_default_constructor_main()
{
}
