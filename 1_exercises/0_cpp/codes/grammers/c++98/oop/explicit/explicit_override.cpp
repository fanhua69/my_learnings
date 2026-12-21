// uuid: 7c9f12d0-8ec0-45b1-9c73-977a67b4c616

//
//  explicit_override.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-29.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class Base
{
    public:
        virtual void func() = 0;
};

class Derived final: public Base
{
    public :
        void func() override
        {
            int a = 0;
        } ;
};

} // === compiling unit namespace end

//class Derived3 : public Derived    // invalid , since Derived is final
//{
//    public :
//
//};

void explicit_override_main()
{
}
