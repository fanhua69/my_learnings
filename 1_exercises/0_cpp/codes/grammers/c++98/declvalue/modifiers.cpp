// uuid: 268329a9-07a4-4b58-8755-507b9a6ac2a5

//
//  modifiers.cpp
//  testcpp3
//
//  Created by hua fan on 2025-07-22.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void modifiers_main()
{
    vector<int> v{1,2,3,4,5,6,7};
    vector<int> t;
    std::copy(v.begin(), v.end(), std::back_inserter(t));
    printc(t);

    std::copy_backward(v.begin(),v.begin() + 2 , t.begin() + 4);

    cout<<endl;
    printc(t);

    std::copy_if(v.begin(),v.end(), t.begin(),[](int x){ return  x > 5;});
    printc(t);

    std::copy_n(v.begin(), 4, t.begin());
    printc(t);

    std::fill(t.begin(), t.end(), 111);
    printc(t);

    std::fill_n(t.begin(), 4, 113);
    printc(t);

    std::generate(t.begin(), t.end(), [](){return 1234;});
    printc(t);

    std::generate_n(t.begin(), 3, [](){return 333;});
    printc(t);

    std::iter_swap(v.begin(), v.begin() + 3);
    printc(v);

    vector<int> vr {1,2,2,2,2,3,4,5,6};
    vr.erase(std::remove(vr.begin(), vr.end(), 2), vr.end());
    printc(vr);

    vector<int> vu { 1,2,3,3,9, 4,4,4,5,6,7,7,7};
    std::sort(vu.begin(), vu.end());
    printc(vu);

    auto itu = std::unique(vu.begin(), vu.end());
    printc(vu);

    vu.erase(itu, vu.end());
    printc(vu);

    map<int, vector<pair<int,int>>> m;
    m[0]= {{1,2},{3,4}};
    m[1]= {{11,21},{31,41}};

    printc(m);
}
