// uuid: 4f196461-ca8e-42fd-9808-9bba5e3bf736

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void uppercase__main()
{
    int value = 255;
    cout << hex << value << '\n';
    cout << std::uppercase << hex << 255 << '\n';
    cout << std::uppercase << std::oct << 255 << '\n';

    cout << hex ;
    cout << showbase ;
    cout << scientific ;
    cout << value << '\n';
}

/*
操纵符	作用
std::hex	十六进制
std::dec	十进制
std::oct	八进制
std::showbase	显示进制前缀
std::noshowbase	不显示进制前缀
std::uppercase	大写格式
std::nouppercase	小写格式
std::scientific	科学计数法
std::fixed	固定小数格式
std::setprecision()	设置精度
*/