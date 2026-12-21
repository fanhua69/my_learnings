// uuid: 0e3ef010-f5e7-4022-b79d-b54d584db877

//
//  filesystem1.cpp
//  testcpp3
//
//  Created by hua fan on 2025-06-22.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void filesystem1_main()
{
    const string path = "/Users/huafan/";
    std::filesystem::recursive_directory_iterator it(path), itend;
    while(it != itend)
    {
        try{
            cout << it.depth() << endl;
            cout << it->path() << endl;
            ++it;
        }
        catch(const std::filesystem::filesystem_error &e)
        {
        }
    }
}
