// uuid: 9bd27acb-417d-45ad-aa88-daf486750e11

//
//  inlinevariable.cpp
//  testcpp3
//
//  Created by hua fan on 2025-09-23.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class test
{
public:
    explicit test(int n )
    {
        m_data = n;
    }

    friend inline ostream & operator << (ostream &o, const test&t)
    {
        return o;
    }
    friend inline void ttt(test& a)
    {}

protected:

    int m_data;

};

void foo()
{
    class tt
    {
    public:
        void hello()
        {
            cout << "heelo " << endl;
        };
    };

    tt t;
    t.hello();
}

} // === compiling unit namespace end

void inlinevariable_main()
{
    test t(123);

    cout << t << endl;
    ttt(t);

    foo();
}
