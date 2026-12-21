// uuid: 09b0bafc-35f8-4f8b-9067-4804f3ab18f3

#include "headers.h"

namespace // === compiling unit namespace start
{

    class A {
        public:
        A () { speak();}
        virtual void speak() {
            cout <<" A speak" << endl;
        }
    };

    class B : public A {
        public:
        B () { speak();}
        virtual void speak() override {
            cout <<" B speak" << endl;
        }
    };

    class C : public B {
        public:
        C () { speak();}
        virtual void speak() override {
            cout <<" C speak" << endl;
        }
    };

} // === compiling unit namespace end

void constructor_virtual_function_calling_main()
{
    C c;
    /** output
        A speak
        B speak
        C speak
    **/
}
