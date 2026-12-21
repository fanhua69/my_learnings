// uuid: d2410559-f8c7-4421-91f4-3b64787bffed

//
//  nested_exception.cpp
//  cppexer5
//
//  Created by hua fan on 2026-12-03.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

void print_exception_chain(const std::exception& e, int depth = 0) {
    std::cerr << std::string(depth * 2, ' ') << "Exception: " << e.what() << '\n';
    try {
        std::rethrow_if_nested(e);
    } catch (const std::exception& nested) {
        print_exception_chain(nested, depth + 1);
    } catch (...) {
        std::cerr << std::string((depth + 1) * 2, ' ') << "Non-std::exception nested\n";
    }
}

void low_level_read() {
    throw std::runtime_error("disk I/O timeout on sector 4096");
}

void mid_level_parse() {
    try {
        low_level_read();
    } catch (...) {
        std::throw_with_nested(std::runtime_error("failed to parse index header"));
    }
}

void high_level_service() {
    try {
        mid_level_parse();
    } catch (...) {
        std::throw_with_nested(std::runtime_error("entitlement snapshot load failed"));
    }
}

} // === compiling unit namespace end

void nested_exception_main() {
    try {
        high_level_service();
    } catch (const std::exception& e) {
        print_exception_chain(e);
    }
    return;
}