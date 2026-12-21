// uuid: cc6fba30-03f8-44c8-bbc3-13d2f49761c8

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Base
    {
        public:
        int value = 10;
    };

    class Derived : public Base
    {
        public:
        double value = 3.14;
    };

} // === compiling unit namespace end

void value_name_hiding_main()
{
    Derived d;
    cout << d.value << endl;
    cout << d.Base::value << endl;
}
