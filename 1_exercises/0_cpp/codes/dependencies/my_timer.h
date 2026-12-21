#pragma once

#include <chrono>
#include <ctime>
#include <string>

class TimerClock
{
public:
    TimerClock()
        : _start(std::chrono::steady_clock::now()),
          _wall_start(std::chrono::system_clock::now()) {}

    double get_seconds() const
    {
        return std::chrono::duration<double>(elapsed()).count();
    }

    double get_milliseconds() const
    {
        return std::chrono::duration<double, std::milli>(elapsed()).count();
    }

    long long get_micro_seconds() const
    {
        return std::chrono::duration_cast<std::chrono::microseconds>(elapsed()).count();
    }

    std::string start_time_str() const
    {
        std::time_t t = std::chrono::system_clock::to_time_t(_wall_start);
        return std::ctime(&t);
    }

    std::string now_time_str() const
    {
        std::time_t t = std::time(nullptr);
        return std::ctime(&t);
    }

private:
    std::chrono::steady_clock::duration elapsed() const
    {
        return std::chrono::steady_clock::now() - _start;
    }

    std::chrono::steady_clock::time_point _start;
    std::chrono::system_clock::time_point _wall_start;
};
