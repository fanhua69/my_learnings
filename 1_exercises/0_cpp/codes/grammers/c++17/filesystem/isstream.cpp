// uuid: c1d825c8-1e51-41e3-b618-3cf9f8de65b5

//
//  isstream.cpp
//  testcpp3
//
//  Created by hua fan on 2025-08-29.
//

#include "headers.h"

#include <fstream> //

namespace // === compiling unit namespace start
{

std::pair<int,int> read_text_file(const std::string &filePath, bool &success)
{
    int mindata = INT_MAX;
    int maxdata = INT_MIN;
    success = false;

    std::ifstream file(filePath);
    if (!file.is_open()) {
        std::cerr << "Error: Could not open the file:" << filePath << std::endl;
    }
    else {
        string line;
        while (std::getline(file, line)) {
            std::istringstream iss(line);
            int num;
            if (iss >> num) {
                mindata = min(num, mindata);
                maxdata = max(num, maxdata);
            }
        }

        success = true;
    }

    return {mindata, maxdata};
}

} // === compiling unit namespace end

void isstream_main()
{
    std::string filePath;
    std::cout << "Enter the path to the text file: ";
    std::getline(std::cin, filePath);

    bool success = false;
    std::pair<int,int> res = read_text_file(filePath, success);
    if(success)
    {
        cout << "Minumum of the data: " << res.first << endl;
        cout << "Maximum of the data: " << res.second << endl;
    }
    else
    {
        cout << "Failed to read the file : " << filePath << endl;
    }
}
