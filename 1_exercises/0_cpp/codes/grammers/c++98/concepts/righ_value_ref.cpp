// uuid: 4494b8b0-06db-4068-9f3a-513a8a0c6f10

//
//  righ_value_ref.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-31.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

static void ref(int &v)
{
    cout << "left value : " << v << endl;
}

static void ref(int &&v)
{
    cout << "right value : " << v << endl;
}

template <typename T>
void pass(T && v)
{
    cout << "Normal Template && pass: " ;
    ref(v);

    cout << "using forwart<T> :";
    ref(std::forward<T>(v));

    cout << "using move :";
    ref(std::move(v));

    cout << "using static_cast<T&&> :";
    ref(static_cast<T&&>(v));
}

} // === compiling unit namespace end

void righ_value_ref_main()
{
    cout << "Pass right value :" << endl;
    pass(1);

    cout << "Pass left value:" << endl;
    int l = 1;
    pass(l);
}

