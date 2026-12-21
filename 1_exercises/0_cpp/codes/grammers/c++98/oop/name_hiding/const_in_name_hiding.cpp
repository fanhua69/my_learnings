// uuid: f95f5bc5-328e-4956-902f-e93833ff3aa6

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Base {
        public:
        virtual void show() const {}
    };

    class Derived : public Base
    {
        public:
        void show() const override {}
    };

} // === compiling unit namespace end

void const_in_name_hiding_main()
{
}
