// uuid: 6bb680b1-1895-4320-90b7-c1a583016549

//
//  enumclass.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-27.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

enum class Animals
{
    Bear,
    Cat,
    Chicken
};

enum class Birds
{
    Eagle,
    Duck,
    Chicken
};

} // === compiling unit namespace end

void enumclass_main()
{
    Animals a;
    cout << (int) a << endl;
    cout << (int)Animals::Chicken << endl;
    a = Animals::Chicken;

    cout << (int)Birds::Chicken << endl;
}
