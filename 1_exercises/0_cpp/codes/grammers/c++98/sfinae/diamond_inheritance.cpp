// uuid: 08120af3-a502-478c-bb11-1304e679c420

//
//  diamond_inheritance.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-26.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class A { public: int x; };
class B : virtual public A {};
class C : public A {};
class D : public B, public C {};

} // === compiling unit namespace end

void diamond_inheritance_main()
{
    D d;
    d.B::x = 10;
    d.C::x = 20;

    cout << d.B::x << ", " << d.C::x << endl;
}
