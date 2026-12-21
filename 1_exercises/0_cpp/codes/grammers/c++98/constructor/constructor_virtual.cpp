// uuid: 0359eff7-a389-40a8-b3a5-134f18d79caa

//
//  constructor_virtual.cpp
//  testcpp3
//
//  Created by hua fan on 2024-11-14.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

// [1.2.6.02.6.11_思考与练习](@tb:3dde42f8-4c61-4358-8eee-7383f0332c8e:30)
class Dog3
{
public:
    Dog3() { cout << "Dog born" << endl; }
    virtual void bark() { cout << "I am just a dog " << endl; bark();}
    void seeCat() { bark();};
    virtual ~Dog3() { cout << " base dog destructed " << endl;}
};

class YellowDog3: public Dog3
{
public:
    YellowDog3() { cout << "Yellow dog born" << endl;}
    virtual void bark() override { cout << "I am a yellow dog" << endl;}
    virtual ~YellowDog3() { cout << "Yellow dog destructed" << endl; }
};

} // === compiling unit namespace end

void constructor_virtual_main()
{
    YellowDog3 d;
    d.seeCat();
}
