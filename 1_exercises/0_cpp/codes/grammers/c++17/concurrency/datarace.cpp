// uuid: 025fd373-f8bf-4add-b592-6e584242a020

//
//  datarace.cpp
//  cppexer5
//
//  Created by hua fan on 2026-10-25.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

int counter = 0;

} // === compiling unit namespace end

void datarace_main()
{
    std::thread writer([] {
        for (int i = 0; i < 100'000'000; ++i) {
            counter = i;
        }
    });

    std::thread reader([] {
        for (int i = 0; i < 100'000'000; ++i) {
            int value = counter;
            (void)value;
        }
    });

    writer.join();
    reader.join();

    std::cout << "Final counter: " << counter << '\n';
}
