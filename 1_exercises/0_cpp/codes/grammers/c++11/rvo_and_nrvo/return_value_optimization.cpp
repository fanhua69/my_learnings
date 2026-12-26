// uuid: 6d4f8d69-ab11-45af-883e-2b74714f94ea

#include "headers.h"

namespace // === compiling unit namespace start
{

    class widget {
        public:
        widget() {
            cout << "Constructor\n";
        }

        widget(const widget &)
        {
            std::cout << "Copy constructor\n";
        }

        widget(widget &&) noexcept
        {
            cout << "Move constructor\n";
        }

        ~widget() noexcept
        {
            std::cout << "Destructor\n";
        }

    };

    // [5.1.4.16.8 返回值优化：RVO、NRVO 与移动构造](@tb:d7331ec8-2f6d-4033-b518-b0f9649894e4:67)

    // C++17 起，适用场景下保证性复制消除（Guaranteed Copy Elision）使返回对象直接构造在最终结果位置。
    widget create_widget() {
        return widget {};
    }

    //这里使用 NRVO（Named Return Value Optimization）。
    // 编译器可以直接在调用者提供的返回对象存储位置构造 `widget`。
    widget create_widget_2() {
        widget w;
        return w;
    }

    // std::move(widget) 产生将亡值表达式。通常会调用移动构造函数。
    // 但是显式移动可能阻止 NRVO，因此一般不推荐这样写:
    widget create_widget_3() {
        widget widget;
        return std::move(widget);
    }

} // === compiling unit namespace end

void return_value_optimization_main()
{
    widget w = create_widget();
    widget w2 = create_widget_2();
    auto w3 = create_widget_3();
}
