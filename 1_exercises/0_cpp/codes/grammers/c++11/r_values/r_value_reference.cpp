// uuid: c64992cb-568e-41fb-97d3-a3b0658b2b08

#include "headers.h"

namespace // === compiling unit namespace start
{

    void process(int &value)
    {
        cout << "L value: " << value << "\n";
    }

    void process(int && value)
    {
        cout << "R value: " << value << "\n";
    }

} // === compiling unit namespace end

void r_value_reference_main()
{
    int &&value = 100;  //
    process(value);
    process(std::move(value));
}

// [5.1.4.16.2 右值引用变量本身仍然是左值](@tb:0ae01889-440d-45dd-a36d-24ef68ed6537:7)