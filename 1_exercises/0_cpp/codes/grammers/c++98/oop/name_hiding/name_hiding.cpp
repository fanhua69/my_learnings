// uuid: ec9db099-c34b-4c1e-8c94-364d507867d3

#include "headers.h"

namespace // === compiling unit namespace start
{

class Base {
    public:
    virtual void show(int) {
        std::cout << "Base : << show (int) \n";
    }

    virtual void show(double ) {
        std::cout << "Base : show double \n";
    }
};

class Derived  : public Base {
    public:
    using Base::show;
    void show(int) override {
        std::cout << "Derived : show int \n";
    }
};

} // === compiling unit namespace end

void name_hiding_main()
{
    Derived d;
    d.show(1);
    d.show((double)3.13);
}
