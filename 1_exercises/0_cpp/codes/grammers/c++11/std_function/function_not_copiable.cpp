// uuid: 448bb849-319c-44fa-a9b0-d62ab74cff2d

#include "headers.h"

namespace // === compiling unit namespace start
{

} // === compiling unit namespace end

void function_not_copiable_main()
{
    auto p = std::make_unique<int>(42);
    //std::function<void()> f = [p = std::move(p)] {};   // error , std::unique_ptr is not copiable

    std::packaged_task<int()> pt([]{return 1;});
    //std::function<void()> g = std::move(pt);  // error : std::packaged_task is not copiable
}
