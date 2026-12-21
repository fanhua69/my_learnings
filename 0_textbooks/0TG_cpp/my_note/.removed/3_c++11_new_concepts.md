# 3 C++11 新增核心语言特性（New Language Features in C++11）

**介绍（Introduction）**：

C++11 是 C++ 发展史上的一个重要里程碑。它不仅增加了大量标准库组件，还对 C++ 语言本身进行了重大扩展，引入了自动类型推导（Type Deduction）、右值引用（Rvalue References）、移动语义（Move Semantics）、Lambda 表达式（Lambda Expressions）、可变参数模板（Variadic Templates）等重要概念。

这些特性改变了现代 C++ 的编程方式，为后续 C++14、C++17、C++20 等标准的发展奠定了基础。

本章重点介绍 C++11 新增的语言层面概念、设计目的、语法规则以及实际应用。

---

## 3.1 类型推导（Type Deduction）

### 3.1.1 `auto` 自动类型推导

- 根据初始化表达式自动推导变量类型。
- `auto` 的类型推导规则。
- `auto` 与引用（Reference）的关系。
- `auto` 与 `const` 的关系。
- `auto` 与指针（Pointer）的关系。
- `auto` 与数组（Array）的关系。
- `auto` 与函数返回类型。
- `auto` 在迭代器（Iterator）中的应用。

### 3.1.2 `decltype` 类型查询

- `decltype` 的基本语法。
- 根据表达式推导类型。
- `decltype` 与 `auto` 的区别。
- `decltype` 的 Value Category（值类别）规则。
- `decltype((expression))` 与 `decltype(expression)` 的区别。
- `decltype(auto)` 的概念及其 C++14 扩展。

### 3.1.3 尾置返回类型（Trailing Return Type）

- `auto function() -> return_type` 语法。
- 为什么需要尾置返回类型。
- 结合 `decltype` 推导函数返回类型。
- 模板函数中的尾置返回类型。

---

## 3.2 值类别与移动语义（Value Categories and Move Semantics）

### 3.2.1 C++11 值类别体系

- Lvalue（左值）。
- Xvalue（将亡值）。
- Prvalue（纯右值）。
- Glvalue（泛左值）。
- Rvalue（右值）。
- C++11 之前的值类别与 C++11 之后的变化。

### 3.2.2 右值引用（Rvalue Reference）

- 左值引用（Lvalue Reference）。
- 右值引用（Rvalue Reference）。
- `T&` 与 `T&&` 的区别。
- 右值引用的绑定规则。
- 为什么需要右值引用。
- 右值引用与临时对象生命周期。

### 3.2.3 移动语义（Move Semantics）

- Copy Semantics（拷贝语义）。
- Move Semantics（移动语义）。
- Copy Constructor（拷贝构造函数）。
- Move Constructor（移动构造函数）。
- Copy Assignment Operator（拷贝赋值运算符）。
- Move Assignment Operator（移动赋值运算符）。
- 移动语义如何避免不必要的内存分配与复制。
- Moved-from Object（移动后对象）的状态。

### 3.2.4 `std::move`

- `std::move` 的作用。
- `std::move` 并不执行移动操作。
- `std::move` 的本质：类型转换（Cast）。
- `std::move` 与移动构造函数的关系。
- 移动资源所有权的实际案例。

### 3.2.5 引用折叠（Reference Collapsing）

- `T& &` → `T&`。
- `T& &&` → `T&`。
- `T&& &` → `T&`。
- `T&& &&` → `T&&`。
- 引用折叠的规则与应用。

### 3.2.6 完美转发（Perfect Forwarding）

- Forwarding Reference（转发引用）。
- Forwarding Reference 与 Rvalue Reference 的区别。
- 模板参数推导与引用折叠。
- `std::forward<T>()` 的作用。
- `std::move` 与 `std::forward` 的区别。
- 完美转发的实际应用。

### 3.2.7 Copy Elision 与 RVO

- Copy Elision（拷贝消除）。
- RVO（Return Value Optimization）。
- NRVO（Named Return Value Optimization）。
- C++11 中的返回值优化。
- C++17 强制拷贝消除与 C++11 的区别。

---

## 3.3 Lambda 表达式（Lambda Expressions）

### 3.3.1 Lambda 基本语法

- Lambda 表达式的组成结构。
- Capture Clause（捕获子句）。
- Parameter List（参数列表）。
- Mutable Specifier（mutable 修饰符）。
- Return Type（返回类型）。
- Function Body（函数体）。

### 3.3.2 Lambda 捕获机制（Capture Mechanism）

- Capture by Value（值捕获）。
- Capture by Reference（引用捕获）。
- 默认捕获 `[=]`。
- 默认捕获 `[&]`。
- 显式捕获变量。
- 混合捕获。
- 捕获 `this` 指针。

### 3.3.3 Lambda 的类型与实现机制

- Lambda 的匿名闭包类型（Closure Type）。
- Lambda 与函数对象（Function Object）的关系。
- 编译器生成的闭包对象。
- Lambda 与函数指针的区别。
- Lambda 与 `std::function` 的区别。

### 3.3.4 Lambda 的实际应用

- STL 算法中的 Lambda。
- `std::sort` 自定义比较器。
- `std::find_if` 条件查找。
- `std::for_each` 元素遍历。
- Lambda 与线程任务。
- Lambda 与异步任务。

### 3.3.5 Lambda 的标准演进

- C++11：基本 Lambda 与捕获机制。
- C++14：泛型 Lambda（Generic Lambda）、初始化捕获（Init-capture）。
- C++17：`*this` 捕获。
- C++20：模板 Lambda（Template Lambda）、显式模板参数列表。

---

## 3.4 可变参数模板（Variadic Templates）

### 3.4.1 可变参数模板基础

- Template Parameter Pack（模板参数包）。
- Function Parameter Pack（函数参数包）。
- `typename... Args` 语法。
- `Args... args` 语法。
- Parameter Pack 的基本使用。

### 3.4.2 参数包展开（Pack Expansion）

- 参数包展开的基本语法。
- `args...` 展开。
- 展开模式（Expansion Pattern）。
- 参数包与递归模板。
- 零参数包（Empty Parameter Pack）。

### 3.4.3 参数包递归展开

- 递归函数模板。
- 终止重载（Terminal Overload）。
- 参数逐个展开。
- 编译期递归与运行期递归的区别。

### 3.4.4 Fold Expression 的演进

- C++11：通过递归实现参数包处理。
- C++17：Fold Expressions（折叠表达式）。
- 左折叠与右折叠。
- 一元折叠与二元折叠。

### 3.4.5 可变参数模板的实际应用

- 通用日志函数。
- 类型安全的格式化输出。
- 完美转发工厂函数。
- `std::make_shared` 的设计基础。
- Tuple 等泛型组件的实现基础。

---

## 3.5 统一初始化（Uniform Initialization）

### 3.5.1 Brace Initialization

- 花括号初始化 `{}`。
- Direct-list-initialization（直接列表初始化）。
- Copy-list-initialization（复制列表初始化）。
- Aggregate Initialization（聚合初始化）。
- C++11 统一初始化的设计目的。

### 3.5.2 `std::initializer_list`

- `std::initializer_list<T>` 的概念。
- 初始化列表构造函数。
- `initializer_list` 的底层行为。
- 初始化列表的元素类型推导。
- `initializer_list` 与容器初始化。

### 3.5.3 Narrowing Conversion

- 窄化转换（Narrowing Conversion）。
- 花括号初始化对窄化转换的限制。
- `int` 与 `double` 的转换。
- 编译期错误与传统初始化的区别。

### 3.5.4 初始化方式的差异

- Copy Initialization（复制初始化）。
- Direct Initialization（直接初始化）。
- List Initialization（列表初始化）。
- `()` 与 `{}` 的区别。
- `std::initializer_list` 构造函数的优先级。

---

## 3.6 空指针与类型安全（Null Pointer and Type Safety）

### 3.6.1 `nullptr`

- C++11 引入 `nullptr` 的原因。
- `NULL` 的历史问题。
- `nullptr` 与整数 `0` 的区别。
- `nullptr` 与 `NULL` 的区别。
- `nullptr_t` 类型。
- 函数重载中的 `nullptr`。

### 3.6.2 强类型枚举（Scoped Enumeration）

- 传统 `enum` 的问题。
- `enum class`。
- `enum struct`。
- Scoped Enumeration（作用域枚举）。
- 强类型枚举的类型安全。
- 底层类型指定（Underlying Type）。
- 枚举值的作用域规则。

---

## 3.7 编译期编程（Compile-time Programming）

### 3.7.1 `constexpr`

- Constant Expression（常量表达式）。
- `constexpr` 变量。
- `constexpr` 函数。
- 编译期计算（Compile-time Evaluation）。
- `constexpr` 与 `const` 的区别。
- C++11 对 `constexpr` 函数的限制。

### 3.7.2 `static_assert`

- 静态断言（Static Assertion）。
- 编译期条件检查。
- `static_assert` 的基本语法。
- 模板参数约束。
- 与运行期 `assert()` 的区别。

### 3.7.3 类型特征（Type Traits）

- Type Traits 的概念。
- `std::is_integral`。
- `std::is_floating_point`。
- `std::is_pointer`。
- `std::is_same`。
- `std::is_base_of`。
- `std::enable_if`。
- `std::decay`。
- 类型特征在模板元编程中的作用。

---

## 3.8 类与对象的新特性（New Class Features）

### 3.8.1 默认成员函数控制

- `= default`。
- `= delete`。
- Defaulted Functions（默认化函数）。
- Deleted Functions（删除函数）。
- 禁止拷贝构造与拷贝赋值。
- 控制特殊成员函数的生成。

### 3.8.2 委托构造函数（Delegating Constructors）

- Delegating Constructor 的概念。
- 构造函数之间的委托。
- 避免构造函数代码重复。
- 委托构造函数的初始化规则。

### 3.8.3 继承构造函数（Inheriting Constructors）

- `using Base::Base`。
- 继承基类构造函数。
- 构造函数继承规则。
- 继承构造函数与成员初始化。

### 3.8.4 Override 与 Final

- `override` 关键字。
- `final` 关键字。
- Virtual Function Override 检查。
- 禁止进一步派生。
- 禁止虚函数重写。
- `override` 与 `final` 的区别。

### 3.8.5 类成员初始化（In-class Member Initializers）

- 非静态数据成员初始化。
- Non-static Data Member Initializers。
- 默认成员初始值。
- 成员初始化列表与类内初始化的优先级。
- C++11 成员初始化的新规则。

### 3.8.6 显式转换运算符（Explicit Conversion Operators）

- `explicit operator bool()`。
- 隐式类型转换的问题。
- Explicit Conversion Operator。
- Contextual Conversion to bool。
- 类型安全与资源管理类中的应用。

---

## 3.9 其他重要语言特性（Other Language Features）

### 3.9.1 Range-based for Loop

- 范围 for 循环。
- `for (auto x : container)`。
- `for (auto& x : container)`。
- `for (const auto& x : container)`。
- Range-based for 的底层迭代机制。
- 与传统 Iterator Loop 的区别。

### 3.9.2 Alias Declaration

- `using` 类型别名。
- `typedef` 与 `using` 的区别。
- Alias Declaration（别名声明）。
- Alias Template（别名模板）。
- 模板类型别名的应用。

### 3.9.3 Raw String Literal

- 原始字符串字面量 `R"(...)"`
- 避免转义字符。
- 自定义分隔符。
- Windows 路径与正则表达式中的应用。

### 3.9.4 Unicode Character Types

- `char16_t`。
- `char32_t`。
- `u` 前缀。
- `U` 前缀。
- UTF-16 与 UTF-32 字符类型。

### 3.9.5 Long Long Integer

- `long long` 整数类型。
- 最小宽度保证。
- `LL` 与 `ULL` 后缀。

### 3.9.6 Alignment Support

- `alignof` 运算符。
- `alignas` 说明符。
- 对齐要求（Alignment Requirement）。
- 内存对齐与数据布局。
- Cache Line 对齐的基础。

### 3.9.7 Thread-local Storage

- `thread_local` 关键字。
- Thread-local Variable（线程局部变量）。
- 每个线程独立的变量实例。
- 与 `static`、`global` 变量的区别。

### 3.9.8 Attributes

- Attribute Syntax：`[[...]]`。
- `[[noreturn]]`。
- `[[carries_dependency]]`。
- 标准属性与编译器扩展属性的区别。

### 3.9.9 Unicode Universal Character Names

- `\uXXXX`。
- `\UXXXXXXXX`。
- Universal Character Name（通用字符名称）。
- Unicode 码点与源代码字符表示。

---

## 3.10 C++11 新特性总结（C++11 Feature Summary）

### 3.10.1 核心语言特性分类

| 分类 | 核心特性 |
|---|---|
| 类型系统 | `auto`、`decltype` |
| 值类别 | Lvalue、Xvalue、Prvalue |
| 移动语义 | Rvalue Reference、`std::move`、`std::forward` |
| 函数式编程 | Lambda Expressions |
| 泛型编程 | Variadic Templates |
| 初始化 | Uniform Initialization、`initializer_list` |
| 类型安全 | `nullptr`、`enum class` |
| 编译期编程 | `constexpr`、`static_assert` |
| 类与对象 | `=default`、`=delete`、`override`、`final` |
| 循环 | Range-based for |
| 类型别名 | `using`、Alias Templates |
| 内存布局 | `alignas`、`alignof` |
| 并发基础 | `thread_local` |

### 3.10.2 C++11、C++14、C++17 语言特性演进

- C++11：现代 C++ 的基础。
- C++14：完善 C++11 的类型推导、Lambda 和编译期计算。
- C++17：进一步增强模板编程、类型推导和编译期计算。
- C++20：Concepts、Ranges、Coroutines、Modules 等重大语言扩展。

### 3.10.3 现代 C++ 编程思想的变化

- 从显式类型声明转向类型推导。
- 从深拷贝转向移动语义。
- 从函数指针转向 Lambda 与 Callable。
- 从手工模板重载转向更强大的泛型编程。
- 从运行期计算转向更多编译期计算。
- 从隐式转换转向更严格的类型安全。

---

## 导航

⬅️ 上一节：[2 std::apply](2_std::apply/2.0_介绍.md)

⏺️ 当前节：[3 C++11 New Concepts](3_c++11_new_concepts.md)

➡️ 下一节：无（这是本目录的最后一页）

⬆️ 返回上级：[my note](0_大纲.md)

↕️ 教材名称：[my note](0_大纲.md)

🆗 本教材采用中英双语编写，Markdown 格式。
