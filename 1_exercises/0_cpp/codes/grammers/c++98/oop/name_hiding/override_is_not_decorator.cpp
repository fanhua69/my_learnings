// uuid: 51ebfb36-ca74-490f-9b95-11119574fed2

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Base {
        public:
        virtual void process (int) {
            cout << "Base \n";
        }
    };

    class Derived : public Base
    {
        public :
        using Base::process;
        void process(int) override {
            cout << "Derived int \n";
        }
    };

} // === compiling unit namespace end

void override_is_not_decorator_main()
{
    Derived d;
    d.process((int)10);
}
