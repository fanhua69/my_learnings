// uuid: bea6eac6-694e-4568-8112-24af4a5831d2

//
//  template_specialization.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-21.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
struct Printer
{
    static void print(T x)
    {
        cout << "Generic" << x << endl;
    }
};

template <>
struct Printer<int>
{
    static void print(int x)
    {
        cout << " int " << x <<  endl;
    }
};

template <typename T>
auto fooo(T t) -> decltype(t + 1, void())
{
    cout << t + 1 << endl;
}

template <typename T>
auto fooo(T t) ->decltype(t.size(), std::declval<T>())
{
    cout << "sizable" << endl;
    return t;
}

} // === compiling unit namespace end

void template_specialization_main()
{
    Printer<int>::print(123.123);
    Printer<float>::print(2134.3214);
    int n = 0;
    fooo(n);

//    string s = "aaa";
//    fooo(s);
    vector<int> v;
    fooo(v);
}
