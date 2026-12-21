// uuid: e30981ad-ba48-4463-afe3-84ac705e4c4e

#include "headers.h"

namespace // === compiling unit namespace start
{

     class A {
        public:
        A () = default;
        ~A() { speak();}
        virtual void speak() {
            cout <<" A speak" << endl;
        }
    };

    class B : public A {
        public:
        B () = default;
        ~B() { speak();}

        virtual void speak() override {
            cout <<" B speak" << endl;
        }
    };

    class C : public B {
        public:
        C () = default;
        ~C() { speak();}

        virtual void speak() override {
            cout <<" C speak" << endl;
        }
    };

} // === compiling unit namespace end

void destructor_virtual_function_calling_main()
{
    //A a;
    // B b;
    C c;
/* output 
     C speak
     B speak
     A speak
 */
}
