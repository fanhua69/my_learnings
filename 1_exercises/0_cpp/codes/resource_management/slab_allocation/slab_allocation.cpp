// uuid: bae86795-a436-4200-ab3a-94d9733cbb3c

// 一句话：析构函数不写异常说明时，默认就是 noexcept；只有某个基类或成员的析构函数可能抛异常时，它才会跟着变成 noexcept(false)。

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void slab_allocation_main()
{
}

