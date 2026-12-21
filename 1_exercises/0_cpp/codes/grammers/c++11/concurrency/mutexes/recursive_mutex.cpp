// uuid: b9147709-9afa-4b0d-b1a3-5a6a51e5ac49

#include "headers.h"

namespace // === compiling unit namespace start
{

    class MyClass
    {
        private:
            std::recursive_mutex mtx;
        public:
            void func1()
            {
                std::lock_guard<std::recursive_mutex> lock(mtx);
                cout << "func 1 () " << '\n';
            }

            void func2()
            {
                std::lock_guard<std::recursive_mutex> lock(mtx);
                cout << "func 2 " << '\n';

                func1();
            }
    };

} // === compiling unit namespace end

void recursive_mutex_main()
{
    MyClass obj;
    obj.func2();
}
