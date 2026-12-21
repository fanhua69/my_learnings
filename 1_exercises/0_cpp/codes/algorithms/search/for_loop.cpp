// uuid: 615e9da7-3adc-45ab-8746-e9016753ecb2

//
//  for_loop.cpp
//  testcpp3
//
//  Created by hua fan on 2024-02-09.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

struct Employee
{
    Employee(std::string id) : id(id) {}
    std::string id;
    std::vector<std::string> lunch_partners;

    std::mutex m;
    std::string output() const
    {
        std::string ret = "Employee " + id + " has lunch partners: ";
        for(auto n {lunch_partners.size()}; const auto &partner : lunch_partners)
            ret += partner + (--n ? ", " : "");
        return ret;
    }
};

} // === compiling unit namespace end

void search_for_loop_main()
{
}
