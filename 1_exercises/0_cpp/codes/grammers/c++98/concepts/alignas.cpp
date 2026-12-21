// uuid: 4668ab0b-0080-4db3-8544-0d06b51f3046

//
//  alignas.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-11.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct Storage {
    char      a;
    int       b;
    double    c;
    long long d;
};

struct alignas(std::max_align_t) AlignasStorage {
    char      a;
    int       b;
    double    c;
    long long d;
};

} // === compiling unit namespace end

void alignas_main()
{
    std::cout << alignof(Storage) << std::endl;
    std::cout << alignof(AlignasStorage) << std::endl;
}
