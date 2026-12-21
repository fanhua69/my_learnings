// uuid: 4e19110c-5a8a-4c40-b84d-84af3159b7a6

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Example {
    public:
    void process() &{
        std::cout << "Called on lvalue\n";
    }

    void process() && {
        std::cout << "Called on rvalue\n";
    }
};

} // === compiling unit namespace end

void ref_qualifiers_main()
{
    Example obj;

    obj.process();            // lvalue
    Example{}.process();      // rvalue
    std::move(obj).process(); // rvalue
}