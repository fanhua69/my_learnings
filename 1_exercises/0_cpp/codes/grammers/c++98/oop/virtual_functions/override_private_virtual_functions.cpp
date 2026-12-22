// uuid: d1ae9230-b4ad-4c2b-a1eb-ae772ffe9298

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Base {
        private:
        virtual void execute () {
            std::cout << "Base \n";
        }
        public:
        virtual ~Base() = default;
    };

    class Derived : public Base{
        public:
        void execute () override {
            cout << "Derived \n";
        }
    };

} // === compiling unit namespace end

void override_private_virtual_functions_main()
{
    Derived d;
    d.execute();

    Base &b = d;
    //  b.execute(); doesn't pass compiling time;
}

// [1.2.7 介绍](@tb:0b804014-24d3-4a76-b4a8-d71debbde31b:14)