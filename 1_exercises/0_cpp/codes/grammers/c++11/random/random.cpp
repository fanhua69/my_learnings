// uuid: 22c85aef-490d-4196-b473-38a0b29b7bd4

//
//  random.cpp
//  testcpp3
//
//  Created by hua fan on 2024-11-12.
//

#include "headers.h"

#include <any> //
#include <random> //

namespace // === compiling unit namespace start
{

void setAge(const int &a)
{
    int a11= a;
}

void setAge(int &a)
{
    int aa = a;
}

} // === compiling unit namespace end

void random_main()
{
    std::default_random_engine eng;
    cout <<"Min:" << eng.min() << endl;
    cout <<"Max:" << eng.max() << endl;
    cout << eng() << endl;
    cout << eng() << endl;

    std::stringstream ss;
    ss << eng;

    const int a = 10;
    setAge(a);

    std::any a1 = 1012321;
    cout << std::any_cast<int>(a1) << endl;
}

