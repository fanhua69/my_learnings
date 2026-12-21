# C++17：`std::invoke`、`std::apply` 等工具详解

C++17 引入了几个非常重要的 **Callable（可调用对象）** 相关工具，其中最值得掌握的是：

* **`std::invoke`**：统一调用各种 Callable。
* **`std::apply`**：将 Tuple 中的元素展开，作为函数参数传递。
* **`std::invoke_result`**：获取调用表达式的返回类型。
* **`std::is_invocable`**：判断某个 Callable 是否可以使用指定参数调用。
* **`std::is_invocable_r`**：判断 Callable 是否可以调用，并且返回值是否满足指定类型要求。

这些工具主要解决一个核心问题：

> C++ 中可调用对象的种类很多，能不能用统一的方式调用它们，并在编译期判断它们是否可以调用？

---

## 1. Callable 是什么？

C++ 中 Callable（可调用对象）并不只是普通函数。常见的 Callable 有以下几种：

```cpp
#include <iostream>
#include <functional>

void func(int x)
{
    std::cout << x << '\n';
}

// 1. 普通函数指针
void (*fp)(int) = func;

// 2. Lambda
auto lambda = [](int x) {
    std::cout << x << '\n';
};

// 3. 函数对象（Function Object）
struct Printer
{
    void operator()(int x) const
    {
        std::cout << x << '\n';
    }
};

// 4. std::function
std::function<void(int)> f = func;
```

它们都可以通过类似的语法调用：

```cpp
func(10);
fp(10);
lambda(10);
Printer{}(10);
f(10);
```

但是，还有一种特殊情况：**成员函数指针（Pointer to Member Function）**。

```cpp
struct Person
{
    void say(int x)
    {
        std::cout << x << '\n';
    }
};

Person p;
void (Person::*pmf)(int) = &Person::say;

// 成员函数指针不能直接这样调用：
// pmf(10);

// 必须提供对象：
(p.*pmf)(10);

// 如果对象是指针：
Person* ptr = &p;
(ptr->*pmf)(10);
```

你会发现，不同 Callable 的调用方式并不完全一样。这就是 `std::invoke` 要解决的问题。

---

## 2. `std::invoke`：统一调用接口

> **标准**：C++17\
> **头文件**：`#include <functional>`

基本形式：

```cpp
std::invoke(f, args...);
```

* `f`：Callable。
* `args...`：传递给 Callable 的参数。
* **返回值**：与直接调用该 Callable 的返回值一致。

### 2.1 普通函数

```cpp
#include <functional>
#include <iostream>

void print(int x)
{
    std::cout << x << '\n';
}

int main()
{
    std::invoke(print, 100); // 等价于 print(100);
}
```

### 2.2 Lambda

```cpp
auto add = [](int a, int b) {
    return a + b;
};

int result = std::invoke(add, 10, 20);
std::cout << result << '\n'; // 输出：30
```

### 2.3 Function Object

```cpp
struct Multiply
{
    int operator()(int a, int b) const
    {
        return a * b;
    }
};

Multiply multiply;
int result = std::invoke(multiply, 10, 20); // 等价于 multiply(10, 20);
```

### 2.4 成员函数指针

这是 `std::invoke` 最值得理解的地方。

```cpp
#include <functional>
#include <iostream>

struct Person
{
    void say(int x)
    {
        std::cout << "Hello " << x << '\n';
    }
};

int main()
{
    Person p;
    auto pmf = &Person::say;

    std::invoke(pmf, p, 100); // 输出：Hello 100
}
```

注意这里：`std::invoke(pmf, p, 100);`

* 第一个参数是成员函数指针
* 第二个参数是对象
* 第三个参数才是成员函数自己的参数

它等价于 `(p.*pmf)(100);`。如果传递对象指针：

```cpp
Person* ptr = &p;
std::invoke(pmf, ptr, 100); // 等价于 (ptr->*pmf)(100);
```

### 2.5 成员变量指针

`std::invoke` 不仅支持成员函数指针，也支持成员变量指针。

```cpp
struct Person
{
    int age = 30;
};

Person p;
auto pm = &Person::age;

int age = std::invoke(pm, p); // 等价于 p.*pm;
std::cout << age << '\n';     // 输出：30
```

> **注意**：成员变量指针调用并不是执行一个函数，而是访问成员变量。

### 2.6 智能指针也可以

因为 `std::invoke` 支持通过指针访问对象，所以也可以使用智能指针。

```cpp
#include <functional>
#include <memory>
#include <iostream>

struct Person
{
    void say()
    {
        std::cout << "Hello\n";
    }
};

int main()
{
    auto p = std::make_unique<Person>();
    std::invoke(&Person::say, p); // 等价于 p->say();
}
```

### 2.7 `std::invoke` 到底有什么价值？

对于普通业务代码（如 `func(10);`、`lambda(10);`），确实没必要使用 `std::invoke`。\
但是，对于 **Generic Programming（泛型编程）**，情况就不一样了。假设我们编写一个通用函数，接受任意 Callable：

```cpp
template<typename F, typename... Args>
decltype(auto) execute(F&& f, Args&&... args)
{
    return std::invoke(
        std::forward<F>(f),
        std::forward<Args>(args)...
    );
}
```

现在这个 `execute` 可以处理普通函数、Lambda、Function Object、成员函数指针、成员变量指针，而不需要针对不同类型编写不同的调用逻辑。

这就是 `std::invoke` 的真正价值：**为泛型编程提供统一的 Callable 调用机制**。

---