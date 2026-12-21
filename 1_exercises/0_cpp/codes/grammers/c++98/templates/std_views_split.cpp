// uuid: a8def537-b519-4f0b-a590-5550972efcba

//
//  std_views_split.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-17.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class SomeData
{
public:
  // ...
    const std::vector<int>& Get() const { return data_; }
    private:
        std::vector<int> data_;
};

SomeData Foo()
{
    return SomeData();
}

} // === compiling unit namespace end

void std_views_split_main()
{
    using namespace std::literals;

    // returns the original string (not splitted)
    auto splittedWords1 = std::views::split("one:.:two:.:three", ":.:");

    string s = "sasdfsdf";
    cout << std::quoted(s) << endl;
    cout << s << endl;
    cout << std::string_view(s) << endl;

    for (const auto word : splittedWords1)
       // cout << *word << endl;
        std::cout << std::quoted(std::string_view(word));

    std::cout << std::endl;

    auto f = Foo();
    for (int v: f.Get())
    {
        std::cout << v << ',';
    }
}
