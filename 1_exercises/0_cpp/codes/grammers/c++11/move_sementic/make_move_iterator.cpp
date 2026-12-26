// uuid: d805d474-ee2b-4583-82f0-aeb1045e585b

#include "headers.h"

namespace // === compiling unit namespace start
{
} // === compiling unit namespace end

void make_move_iterator_main()
{
    std::vector<std::string> source { "Apple", "Google", "Bloomberg"};
    std::vector<std::string> destination;

    destination.insert(destination.end(),
        source.begin(),
        source.end()
    );

    destination.insert(destination.end(),
        std::make_move_iterator(source.begin()),
        std::make_move_iterator(source.end())
    );

    destination.insert(destination.end(),
        std::make_move_iterator(source.begin()),
        std::make_move_iterator(source.end())
    );

    destination.insert(destination.end(),
        std::make_move_iterator(source.begin()),
        std::make_move_iterator(source.end())
    );

    printc(destination);

    printc(source);
}
