// uuid: 4e4e79c8-e948-4177-9757-d52e5e6c9edd

//
//  regex_search.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-11.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct testOrder
{
//    testOrder() {};
    virtual void testv(){};
    void test(){printc("sdafsdf");};
    static int i;
};

int testOrder::i = 10;

void tttt( auto a)
{
    cout << a << endl;
}

} // === compiling unit namespace end

void regex_search_main()
{
    std::string s = "I know, I'll use2 regular expressions.";

    std::regex self_regex("REGULAR EXPRESSIONS",  std::regex_constants::icase);
    if (std::regex_search(s, self_regex))
    {
        cout << "Text contains " << endl;
    }
    else
    {
        cout << "not found" << endl;
        printc("not fouen");
    }

    std::shared_ptr<testOrder> p = make_shared<testOrder>();
    testOrder aa ;
    p->test();

    const int a = 10;
    const int &b = a;
    auto c = &a;
    cout << typeid(c).name() << endl;

    tttt(10.1);
    tttt("sdfs");
}