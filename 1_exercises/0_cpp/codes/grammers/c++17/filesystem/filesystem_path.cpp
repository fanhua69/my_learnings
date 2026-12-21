// uuid: f4ea0b73-4bdf-48dc-bbf0-a4963987883b

//
//  filesystem_path.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-07.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void filesystem_path_main()
{
    std::filesystem::path sp = std::filesystem::current_path();
    std::filesystem::path mfp = sp / "Makefile.debug";

    cout << sp.string() << endl;
    cout << sp.root_name() << endl;
}
