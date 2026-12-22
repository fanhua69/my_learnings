// uuid: d716bf3a-b9fe-48f8-be55-3b1bc2e7c1ce

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Base {
    public:
        Base() {
        }

        virtual void speak() {
            std::cout << "Base\n";
        }

        virtual ~Base() {
            speak();
        };
    };

    class Derived : public Base {
    public:
        void speak() override {
            std::cout << "Derived\n";
        }
        ~Derived() {
            speak();
        }
    };

} // === compiling unit namespace end
// [1.2.7.10 虚函数与构造、析构过程](@tb:188f0db3-d4c0-4076-a8bb-209ba124357e:36)
void destructor_virtual_main()
{
    Derived d;
}
