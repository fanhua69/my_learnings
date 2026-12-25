// uuid: 2a2ae20b-31ad-43b6-939d-9fc8b9b2ce3a

#include "headers.h"

namespace // === compiling unit namespace start
{

    class test {
        public:
        ~test() noexcept(false)
        {
            throw std::runtime_error("sadf");
        }
    };

} // === compiling unit namespace end

void test_destructor_exception_main()
{
    test a;
}
