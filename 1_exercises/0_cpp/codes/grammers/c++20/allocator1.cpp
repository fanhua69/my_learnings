// uuid: f3d6998e-9794-4db3-8e44-2912c139dba7

//
//  allocator1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-21.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template<typename T>
class CMyAllocator3
{
public:
    using value_type = T;

    CMyAllocator3(){}

    T * allocate(std::size_t size)
    {
        if(size == 0)
            return nullptr;

        return static_cast<T*> (::operator new (sizeof(T) * size));
    }

    void deallocate(T* p, std::size_t size)
    {
        ::operator delete (p);
    }
};

} // === compiling unit namespace end

void allocator1_main()
{
    std::vector<int, CMyAllocator3<int>> v;
    v.reserve(5);
    v.push_back(32);
}
