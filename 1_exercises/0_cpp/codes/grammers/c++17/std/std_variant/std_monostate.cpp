// uuid: 10439256-5a1f-4483-b6b4-0794e919f7b2

#include "headers.h"

namespace // === compiling unit namespace start
{

    struct Connection {
        Connection(int port) {}
    };

} // === compiling unit namespace end

void std_monostate_main()
{
    std::variant<std::monostate, Connection, int> value;
}

// [5.1.7.4 std monostate：空状态类型](@tb:5902c3b2-52f2-412d-8826-0563a236e884:12)