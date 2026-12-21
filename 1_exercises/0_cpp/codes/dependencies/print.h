#pragma once

#include <bitset>
#include <concepts>
#include <iostream>
#include <iterator>
#include <queue>
#include <stack>
#include <string>
#include <type_traits>
#include <utility>

template <typename T>
struct is_printc_pair : std::false_type {};
template <typename T1, typename T2>
struct is_printc_pair<std::pair<T1, T2>> : std::true_type {};
template <typename T>
constexpr bool is_printc_pair_v = is_printc_pair<std::decay_t<T>>::value;

// 适配器：stack / queue / priority_queue
template <typename T>
struct is_adapter : std::false_type {};
template <typename T, typename C>
struct is_adapter<std::stack<T, C>> : std::true_type {};
template <typename T, typename C>
struct is_adapter<std::queue<T, C>> : std::true_type {};
template <typename T, typename C, typename P>
struct is_adapter<std::priority_queue<T, C, P>> : std::true_type {};
template <typename T>
constexpr bool is_adapter_v = is_adapter<std::decay_t<T>>::value;

template <typename T>
constexpr bool is_flat_v =
    std::is_scalar_v<std::decay_t<T>> ||
    std::is_same_v<std::decay_t<T>, std::string> ||
    is_printc_pair_v<T>;

template <typename T>
void printc_one(const T &v)
{
    using D = std::decay_t<T>;

    if constexpr (std::is_same_v<D, const char *> ||
                  std::is_same_v<D, char *> ||
                  (!std::is_array_v<T> &&
                   (std::is_scalar_v<D> || std::is_same_v<D, std::string>)))
    {
        std::cout << v;
    }
    else if constexpr (is_printc_pair_v<D>)
    {
        printc_one(v.first);
        std::cout << " - ";
        printc_one(v.second);
    }
    else if constexpr (is_adapter_v<D>)
    {
        D c = v;  // 拷贝后逐个弹出，不破坏原对象
        bool first = true;
        while (!c.empty())
        {
            if (!first) std::cout << ", ";
            first = false;
            if constexpr (requires { c.top(); })
                printc_one(c.top());
            else
                printc_one(c.front());
            c.pop();
        }
    }
    else if constexpr (std::input_iterator<D> && !std::is_array_v<T>)
    {
        printc_one(*v);
    }
    else  // 容器和数组
    {
        using E = std::decay_t<decltype(*std::begin(v))>;
        constexpr bool flat = is_flat_v<E>;

        for (auto it = std::begin(v); it != std::end(v); ++it)
        {
            printc_one(*it);
            if constexpr (flat)
                if (std::next(it) != std::end(v))
                    std::cout << ", ";
        }
        if constexpr (!flat) std::cout << std::endl;
    }
}

template <typename... Ts>
void printc(const Ts &...args)
{
    ((printc_one(args), std::cout << ' '), ...);
    std::cout << std::endl;
}

template <typename T>
void printb(T t)
{
    std::bitset<16> b(t);
    std::cout << b << " -- " << t << std::endl;
}
