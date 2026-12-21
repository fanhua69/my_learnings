// uuid: 6bf1708d-47ee-4875-a918-502d99f96c28

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void back_inserter_main()
{
    std::vector<int> values{1,2,3,4,5,6};
    std::vector<int> result;

    std::transform(values.begin(),
                    values.end(),
                    std::inserter(result, result.end()),
                    [](int x) {
                        return x *x ;
                    }
                );

    printc(values);
    printc(result);
}
