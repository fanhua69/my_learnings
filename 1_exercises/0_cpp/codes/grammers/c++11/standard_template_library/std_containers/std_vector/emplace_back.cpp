// uuid: f6c2dc76-eed7-4e75-a5d8-20ab2267efaf

//
//  emplace_back.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-21.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class emplace_test
{
public:
    emplace_test(int num) : num(num)
    {
        cout << num << endl;
        cout << "constructor..." << endl;
    }

    emplace_test(const emplace_test &other) : num(other.num)
    {
        cout << num << endl;
        printc("copy constructor...");
    }

    emplace_test(emplace_test &&other) : num(other.num)
    {
        cout << num << endl;
        printc("move copy constructor...");
    }

    int num;
};

} // === compiling unit namespace end

void emplace_back_main()
{
    printc("=====================");
    printc("emplace_back");
    vector<emplace_test> v;
    v.emplace_back(3);

    printc("=====================");
    printc("push_back");
    vector<emplace_test> v2;
    v2.push_back(2);

    vector<int> demo1{1,2};
    vector<int> demo2{3,4};

    demo1.emplace(demo1.end(), 3);
    demo1.insert(demo1.begin()+1,  demo2.begin(), demo2.end());
    printc(demo1);

    cout << endl;
    demo1.erase(std::remove(demo1.begin(), demo1.end(), 3),demo1.end());
    printc(demo1);
}
