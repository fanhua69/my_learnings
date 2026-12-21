// uuid: bc7e79e3-825f-4cfc-aa64-c914eddbea2b

//
//  my_allocator2.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
class MyAllocator
{
public:
    using value_type = T;

    MyAllocator() noexcept = default;

    template<typename U>
    MyAllocator(const MyAllocator<U>&) noexcept
    {}

    T * allocate(size_t n) noexcept {
        return static_cast<T*>(::operator new (n * sizeof(T)));
    }

    void deallocate(T *p, std::size_t n) noexcept
    {
        ::operator delete(p);
    }
};

} // === compiling unit namespace end

void my_allocator2_main()
{
}
