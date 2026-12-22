// uuid: 7da7a28f-b828-4ae6-8e1f-9e78793fd1f5

#include "headers.h"

namespace // === compiling unit namespace start
{

class Base {
public:
    virtual void process(int) {
        std::cout << "Base int\n";
    }

    virtual void process(double) {
        std::cout << "Base double\n";
    }
};

class Derived : public Base {
public:
    using Base::process;
    void process(int) override {
        std::cout << "Derived int\n";
    }
};

} // === compiling unit namespace end

void virtual_functions_name_hiding_main()
{
    Derived derived;
    derived.process(10);
    derived.process((double)3.12341);
}

// [1.2.7.9 名称隐藏与虚函数重写](@tb:9adbf166-dfe8-4cc8-bc3f-cbe6b8b1c64c:61)