//
//  foldexpression1.h
//  testcpp3
//
//  Created by hua fan on 2025-06-26.
//
#include <iostream>

using namespace std;

template <typename... Args>
auto sum(Args ... args)
{
    //return (args + ... + 11000);
    (1 + ...  +args);
    return (10000 - ... - args);
}
