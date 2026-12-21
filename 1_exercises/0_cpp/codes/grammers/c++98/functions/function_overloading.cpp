// uuid: 455b738a-7023-4bfa-8562-343da16c595f

//
//  function_overloading.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-30.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void display(int a)
{
    cout << "Displaying  int : " << a << endl;
}

void display(double a)
{
    cout << "Displaying double : " << a << endl;
}

} // === compiling unit namespace end

void function_overloading_main()
{
    int a = 10;

    display(a);

    double b = 20;
    display(b);

    display(10);
    display(10.0);
}
