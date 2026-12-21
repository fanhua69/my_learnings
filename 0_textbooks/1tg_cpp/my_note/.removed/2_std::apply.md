# 2 std::apply

**介绍**: std::apply

## 3. `std::apply`：展开 Tuple 参数

> **标准**：C++17\
> **头文件**：`#include <tuple>`

它的作用：**把 Tuple 中的元素展开，作为参数传递给 Callable**。

假设有一个函数 `int add(int a, int b, int c)` 和一个 `std::tuple<int, int, int> args{10, 20, 30}`。我们希望实现 `add(10, 20, 30)`，但不能直接写 `add(args)`（参数类型不匹配）。

### 3.1 使用 `std::apply`

```cpp
#include <iostream>
#include <tuple>

int add(int a, int b, int c)
{
    return a + b + c;
}

int main()
{
    auto args = std::make_tuple(10, 20, 30);
    int result = std::apply(add, args);

    std::cout << result << '\n'; // 输出：60
}
```

逻辑上相当于：

```cpp
add(
    std::get<0>(args),
    std::get<1>(args),
    std::get<2>(args)
);
```

### 3.2 配合 Lambda

```cpp
#include <iostream>
#include <tuple>

int main()
{
    auto args = std::make_tuple(10, 20);

    auto result = std::apply(
        [](int a, int b) {
            return a + b;
        },
        args
    );

    std::cout << result << '\n'; // 输出：30
}
```

### 3.3 支持成员函数指针

这就把前面两个工具联系起来了。

```cpp
#include <iostream>
#include <tuple>
#include <functional>

struct Calculator
{
    int add(int a, int b)
    {
        return a + b;
    }
};

int main()
{
    Calculator calc;
    auto args = std::make_tuple(&calc, 10, 20);

    auto result = std::apply(&Calculator::add, args);

    std::cout << result << '\n'; // 输出：30
}
```

这里的调用逻辑是 `std::invoke(&Calculator::add, &calc, 10, 20);`，也就是 `calc.add(10, 20);`。

实际上，`std::apply` 的实现机制就是利用类似 `std::invoke` 的调用规则，再通过索引序列展开 Tuple。

| 工具 | 主要作用 |
| :--- | :--- |
| `std::invoke` | 统一调用 Callable |
| `std::apply` | 将 Tuple 展开后调用 Callable |

### 3.4 实际应用场景

例如，在任务系统中，任务参数在运行时以 Tuple 的形式保存：

```cpp
#include <iostream>
#include <tuple>
#include <functional>

int calculate(int a, int b, int c)
{
    return a + b + c;
}

int main()
{
    auto task_args = std::make_tuple(10, 20, 30);

    auto task = [&] {
        return std::apply(calculate, task_args);
    };

    std::cout << task() << '\n'; // 输出：60
}
```

这类机制在以下场景很有用：

* **Task Queue（任务队列）**
* **Thread Pool（线程池）**
* **Deferred Execution（延迟执行）**
* **Callback System（回调系统）**
* **Generic Programming（泛型编程）**

特别是线程池：可以把函数和参数保存起来，等 Worker Thread 取到任务后，再通过 `std::apply` 展开参数执行。

---

## 4. `std::invoke_result`：获取调用返回类型

> **标准**：C++17\
> **头文件**：`#include <type_traits>`

假设我们想在编译期知道 `add(10, 20)` 返回什么类型：

```cpp
auto add = [](int a, int b) {
    return a + b;
};

using Result = std::invoke_result_t<
    decltype(add),
    int,
    int
>;

static_assert(std::is_same_v<Result, int>); // 成立
```

| 表达式 | 含义 |
| :--- | :--- |
| `decltype(add)` | 获取 Lambda 的实际类型 |
| `std::invoke_result_t` | 获取 Callable 调用结果的类型 |
| `std::is_same_v` | 判断两个类型是否相同 |

`std::invoke_result_t` 考虑的是统一的 `INVOKE` 调用规则，因此成员函数指针也可以使用：

```cpp
struct Calculator
{
    double add(int a, int b)
    {
        return a + b;
    }
};

using Result = std::invoke_result_t<
    decltype(&Calculator::add),
    Calculator&,
    int,
    int
>;

static_assert(std::is_same_v<Result, double>);
```

---

## 5. `std::is_invocable`：判断 Callable 能否调用

> **标准**：C++17\
> **头文件**：`#include <type_traits>`

这个工具解决的问题是：**给定一个 Callable 和一组参数，编译期能否成功调用它？**

```cpp
#include <type_traits>

int add(int a, int b)
{
    return a + b;
}

static_assert(
    std::is_invocable_v<decltype(add), int, int>  // 成立
);

static_assert(
    !std::is_invocable_v<decltype(add), int>      // 成立：参数不足，无法调用
);
```

这里使用的是 C++17 提供的变量模板 `std::is_invocable_v<F, Args...>`，比 `std::is_invocable<F, Args...>::value` 更简洁。

### 5.1 `std::is_invocable_r`

进一步，还可以检查返回值是否满足指定类型要求：

```cpp
int add(int a, int b)
{
    return a + b;
}

static_assert(
    std::is_invocable_r_v<int, decltype(add), int, int>         // 成立
);

static_assert(
    std::is_invocable_r_v<double, decltype(add), int, int>      // 成立：int 可隐式转换为 double
);

static_assert(
    !std::is_invocable_r_v<std::string, decltype(add), int, int> // 成立：无法转换为 std::string
);
```

因此，`std::is_invocable_r` 不要求返回类型完全相同，而是检查结果是否满足转换到指定类型的要求。

---

## 6. 四个工具之间的关系

```text
Callable（可调用对象）
普通函数 / Lambda / Function Object / 成员函数指针
 ├── std::invoke        -> 统一调用
 ├── std::apply         -> 展开 Tuple 后调用
 ├── std::invoke_result -> 获取返回类型
 └── std::is_invocable  -> 检查是否可以调用
```

---

## 7. C++11、C++14、C++17 的发展脉络

| 标准 | 相关工具 | 作用 |
| :--- | :--- | :--- |
| **C++11** | `std::function` | 类型擦除，统一保存 Callable |
| **C++11** | `std::bind` | 绑定函数和参数 |
| **C++11** | `std::mem_fn` | 将成员函数指针包装为 Callable |
| **C++11** | `std::result_of` | 推导调用返回类型 |
| **C++14** | `std::result_of` 改进 | 支持更完善的 SFINAE |
| **C++17** | `std::invoke` | 公开统一调用机制 |
| **C++17** | `std::apply` | 展开 Tuple 参数 |
| **C++17** | `std::invoke_result` | 取代 `std::result_of` |
| **C++17** | `std::is_invocable` | 编译期检查 Callable |
| **C++17** | `std::is_invocable_r` | 检查调用及返回类型转换 |

> **特别注意**：`INVOKE` 规则实际上早在 C++11 就已经被标准库内部使用了。C++17 的重要变化是把它通过 `std::invoke` 暴露给程序员使用。

### 后续标准演进

* **C++20**：`std::invoke` 成为 `constexpr`，并引入 `std::invocable` 等 Concepts。
* **C++23**：引入 `std::invoke_r`，允许指定调用结果类型。

---

## 8. 结合 Thread Pool 学习的实战例子

联系 `std::packaged_task`、`std::function`、Task Queue、Worker Thread、Move-only Callable 等概念，下面是一个把 `std::apply` 和任务执行联系起来的小例子：

```cpp
#include <iostream>
#include <tuple>
#include <functional>
#include <utility>

template<typename F, typename... Args>
auto make_task(F&& f, Args&&... args)
{
    return [
        func = std::forward<F>(f),
        params = std::make_tuple(std::forward<Args>(args)...)
    ]() mutable {
        return std::apply(
            std::move(func),
            std::move(params)
        );
    };
}

int add(int a, int b)
{
    return a + b;
}

int main()
{
    auto task = make_task(add, 10, 20);
    std::cout << task() << '\n'; // 输出：30
}
```

这个例子做了三件事：

1. 将函数保存到 `func`。
2. 将函数参数保存到 `params`（Tuple）。
3. 执行任务时，通过 `std::apply` 展开参数并调用函数。

这就是 **Deferred Execution（延迟执行）** 的一个基本实现思路。

> **注意**：这个例子是简化版任务封装，还没有处理异常、返回值共享和任务重复执行等问题。

---

## 9. 本节学习建议与优先级

| 工具 | 学习要求 | 优先级 |
| :--- | :--- | :--- |
| `std::invoke` | 理解所有 Callable 的统一调用，尤其是成员函数指针 | 高 |
| `std::apply` | 理解 Tuple 参数展开 | 高 |
| `std::invoke_result` | 会推导返回类型 | 中 |
| `std::is_invocable` | 会做编译期调用检查 | 中 |
| `std::is_invocable_r` | 理解返回类型转换检查 | 中 |

**建议**：不要死记这些模板的完整声明，首先真正理解两个核心概念：

* **`std::invoke`**：解决不同 Callable 的调用语法不统一的问题。
* **`std::apply`**：解决 Tuple 中的参数如何展开传递的问题。

这两个理解了，其他几个工具就容易多了。

---

*参考资料：cppreference — `std::invoke`、`std::apply`、`std::is_invocable`。*


---

## 导航

⬅️ 上一节：[1 C++17：`std::invoke`、`std::apply` 等工具详解](1_invoke/1.0_介绍.md)
⏺️ 当前节：[2 std::apply](2_std::apply.md)
➡️ 下一节：无（这是本目录的最后一页）
⬆️ 返回上级：[my note](0_大纲.md)
↕️ 教材名称：[my note](0_大纲.md)
🆗 本教材采用中英双语编写，markdown格式
