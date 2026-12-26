// uuid: a0f25116-f50a-4690-acff-08e6fb1a6b6f

#include "headers.h"

namespace // === compiling unit namespace start
{

    void process(int &value) {
        cout << "Process L value \n";
    }

    void process (int && rvalue)
    {
        cout << "Processing rvalue \n";
    }

    template <typename T>
    void wrapper(T && value){
        process(std::forward<T> (value));
    }

} // === compiling unit namespace end

void forwarding_main()
{
    int a = 100;
    process(100);
    process(a);
    process(move(a));

    wrapper(200);
    wrapper(a);
    wrapper(std::move(a));
}
