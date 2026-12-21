// uuid: b1be5949-6dae-4cba-ba57-8fd906a66a50

//
//  bind.cpp
//  testcpp3
//
//  Created by hua fan on 2024-11-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void bind_main()
{
    string s1 = "abcccde";
    string s2 = "abcde";
    int n = count(s1.begin(), s1.end(), 'c');
    printc(n);
    n = count_if(s1.begin(), s1.end(), [](char c) { return c < 'e';});
    printc(n);

    string::iterator it = std::search_n(s1.begin(), s1.end(), 2, 'c');

    cout << *it<< endl;
    s1.erase(it, it+4);
    printc(s1);
    s1.insert(it, 3, 'x');
    printc(s1);

    vector<int> v;
    v.insert(v.begin(), 2, 1234);
    printc(v);

    v.erase(v.begin(), v.begin()+1);
    printc(v);

    s1.replace(1, 2 , 3, 'c');
    printc(s1);
}

