// uuid: 056e0a98-86bd-4871-ba27-0bf56f5087ec

//
//  deducing_this.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-28.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class deducing_this
{
    public:
//        void dt(this const &self, int m, int n)
//        {
//            self.m_data1 = m;
//            self.m_data2 = n;
//        }

    int m_data1;
    int m_data2;
};

} // === compiling unit namespace end

void deducing_this_main()
{
}
