// uuid: 4d5ec205-30f1-41de-916a-2d45e71d418d

/*
> [!tip]
> 如果没有合适的catch, 那么程序terminated, raii还起作用吗？resource还会释放吗?
> 结论：不保证。 找不到匹配的 catch 时会调用 std::terminate()，而此前是否做栈展开是实现定义的，可能完全不析构。
*/

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Resource {
    public:
    Resource()
    {
        std::cout << "Acquire resource\n";
    }

    ~Resource()
    {
        std::cout << "Release resource\n";
    }
    };

void process()
{
    Resource resource;

    std::cout << "Processing\n";

    throw std::runtime_error("process error");
}

} // === compiling unit namespace end

void exception_not_caught_main()
{
    try {
    try {
        process();
    }

    catch (const std::exception& e) {
        throw std::logic_error("dsafdsaf");
        std::cout << e.what() << '\n';
    }
    }
    catch (...)
    {}

// [5.1.1.4 RAII 与异常安全](@tb:7a966a75-f635-4b43-9927-01aea0f33353:82)

} // === compiling unit namespace end
