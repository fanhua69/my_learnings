// uuid: 88352f0f-897b-4f17-aa50-94db34755c3a

//
//  perfect_forwarding.cpp
//  testcpp3
//
//  Created by hua fan on 2023-12-29.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <class T>
void show_type(T& t)
{
    cout << "lvalue:" << t << ", " <<  typeid(t).name() << endl;
}

template <class T>
void show_type(T&& t)
{
    cout << "rvalue:" << t << ", " << typeid(t).name() << endl;
}

template <class T>
void normal_forwarding(T &&t)
{
    show_type(std::forward<T>(t));
}

string get_string()
{
    return "hello world right ";
}

} // === compiling unit namespace end

void perfect_forwarding_main()
{
    string s = "left value hello world";
    normal_forwarding(s);
    normal_forwarding(get_string());
}
