// uuid: ffc07e80-61b8-4cc8-b979-c4ed60a9abfd

#include "headers.h"

namespace // === compiling unit namespace start
{

class Base {
public:
    virtual ~Base() {
        cleanup();
    }

    virtual void cleanup() {
        std::cout << "Base cleanup\n";
    }
};

class Derived : public Base {
public:
    void cleanup() override {
        std::cout << "Derived cleanup\n";
    }

    ~Derived() override {
        std::cout << "Derived destructor\n";
    }
};

} // === compiling unit namespace end

void destructor_and_virtual_function_main()
{
    Derived obj;
// [1.2.2.10.14.03.5_构造函数和析构函数中的虚函数调用](@tb:8b7eee76:11)
}
