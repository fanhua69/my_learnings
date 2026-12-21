// uuid: acf6a7a0-b8a0-47f5-8f3e-4fd66f7ab5ec

#include "headers.h"

namespace // === compiling unit namespace start
{

class Base1 {
public:
// [1.2.6.02.6.11_思考与练习](@tb:3dde42f8-4c61-4358-8eee-7383f0332c8e:7)
    int a = 10;
    virtual ~Base1() = default;
};

class Base2 {
public:
    int a = 20;
    virtual ~Base2() = default;
};

class Derived : public Base1, public Base2 {
    public:
    int a = 30;
};

} // === compiling unit namespace end

void dynamic_casting_main()
{
    Derived obj;

    Base1* p1 = &obj;
    Base2* p2 = &obj;

    void* v1 = dynamic_cast<void*>(p1);
    void* v2 = dynamic_cast<void*>(p2);
    std::cout << (v1 == v2) << '\n';

    cout << v1 << endl;
    cout << v2 << endl;
    cout << p1->a << endl;
    cout << p2->a << endl;
    cout << obj.a << endl;

    void* v11 = dynamic_cast<Base1*>(p1);
    void* v21 = dynamic_cast<Base2*>(p2);
    void* v31 = dynamic_cast<Derived*>(p2);

    cout << "v11:" << v11 << endl;
    cout << "v21:" << v21 << endl;
    cout << "v31:" << v31 << endl;
    cout << "object : " << &obj << endl;
}

