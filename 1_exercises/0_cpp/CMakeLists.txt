cmake_minimum_required(VERSION 3.20)
project(cppexer LANGUAGES CXX)

if(CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU")
    add_compile_options(-fdiagnostics-color=always)
endif()

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)   # 让 IntelliSense 读到真实编译参数

file(GLOB_RECURSE SRCS CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/codes/*.cpp"
)

if(NOT SRCS)
    message(FATAL_ERROR "No C++ source files found under ${CMAKE_CURRENT_SOURCE_DIR}/codes")
endif()

add_executable(cppexer ${SRCS})

target_include_directories(cppexer PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/codes/dependencies"
)

find_package(Threads REQUIRED)
target_link_libraries(cppexer PRIVATE Threads::Threads)

target_compile_options(cppexer PRIVATE -g -O0)
