# 5 C++17 新增特性

**介绍（Introduction）**：

C++17 是继 C++11 之后又一个重要的 C++ 标准版本。它在 C++11 和 C++14 的基础上，进一步完善了语言机制、模板编程、编译期计算、类型系统以及标准库。

C++17 的重要变化包括：

* `if constexpr`：编译期条件分支（Compile-time Conditional）。
* Fold Expressions：折叠表达式，简化可变参数模板。
* Structured Bindings：结构化绑定，简化复合对象的数据访问。
* Class Template Argument Deduction（CTAD）：类模板实参推导。
* Inline Variables：内联变量，解决头文件中变量定义的问题。
* Guaranteed Copy Elision：保证拷贝消除。
* `std::optional`、`std::variant`、`std::any`：新增的类型封装工具。
* `std::string_view`：非拥有型字符串视图。
* `std::filesystem`：标准文件系统操作库。
* Parallel Algorithms：并行算法。
* PMR：多态内存资源（Polymorphic Memory Resources）。

本章分为两大部分：C++17 语言新增特性（Language Features）和 C++17 标准库新增特性（Standard Library Features），并进一步讨论它们在泛型编程、并发编程和高性能系统中的应用。

---

# 第一部分：C++17 语言新增特性

## 5.1 编译期条件分支

### 5.1.1 `if constexpr`

* `if constexpr` 的设计目的。
* `if` 与 `if constexpr` 的区别。
* Compile-time Branching（编译期分支）。
* 编译期条件表达式。
* 不满足条件的分支如何处理。
* `if constexpr` 与模板实例化。
* `if constexpr` 与类型特征（Type Traits）。
* `if constexpr` 与 SFINAE 的区别。
* `if constexpr` 的实际应用。

### 5.1.2 `if constexpr` 与模板编程

* 基于类型的条件分支。
* `std::is_integral`。
* `std::is_floating_point`。
* `std::is_pointer`。
* 不同类型的特化处理。
* 减少模板重载。
* 简化递归模板实现。

### 5.1.3 带初始化语句的条件判断

* `if` 初始化语句。
* `switch` 初始化语句。
* `if (init; condition)`。
* `switch (init; condition)`。
* 变量作用域（Variable Scope）。
* 减少临时变量污染外部作用域。

---

## 5.2 折叠表达式

### 5.2.1 Fold Expressions 基础

* C++11 可变参数模板回顾。
* C++17 Fold Expressions。
* 为什么需要 Fold Expressions。
* 参数包展开与折叠表达式的区别。
* 一元折叠（Unary Fold）。
* 二元折叠（Binary Fold）。

### 5.2.2 四种折叠形式

* Unary Left Fold（一元左折叠）。
* Unary Right Fold（一元右折叠）。
* Binary Left Fold（二元左折叠）。
* Binary Right Fold（二元右折叠）。

### 5.2.3 折叠运算符

* `+`、`-`、`*`、`/`。
* `&&`、`||`。
* `,`（逗号运算符）。
* `<<`、`>>`。
* `&`、`|`、`^`。
* 比较运算符。
* 其他允许的二元运算符。

### 5.2.4 Fold Expressions 实际应用

* 参数求和。
* 参数逻辑判断。
* 批量执行函数。
* 参数包打印。
* 类型安全的通用函数。
* Tuple 遍历。
* 替代部分递归模板。

---

## 5.3 结构化绑定

### 5.3.1 Structured Bindings 基础

* Structured Bindings 的设计目的。
* `auto [a, b] = expression`。
* 结构化绑定的语法。
* 编译器生成的隐藏实体。
* `auto`、`auto&`、`const auto&` 的区别。
* 左值与右值绑定。

### 5.3.2 结构化绑定支持的类型

* Built-in Arrays（内置数组）。
* `std::pair`。
* `std::tuple`。
* Aggregate Types（聚合类型）。
* 自定义类型的结构化绑定。

### 5.3.3 自定义类型支持

* `std::tuple_size`。
* `std::tuple_element`。
* `get()`。
* 结构化绑定的 Tuple Protocol。
* 成员绑定规则。
* 自定义结构化绑定接口。

### 5.3.4 Structured Bindings 实际应用

* `std::map` 遍历。
* 函数多返回值。
* 返回 `std::pair`。
* 返回 `std::tuple`。
* 结构体数据解包。
* 与范围 for 循环结合。

---

## 5.4 类模板实参推导

### 5.4.1 CTAD 基础

* Class Template Argument Deduction（CTAD）。
* C++17 引入 CTAD 的目的。
* C++11/14 模板参数显式指定。
* C++17 自动推导类模板参数。
* Deduction Guides（推导指引）。

### 5.4.2 Deduction Guides

* Implicit Deduction Guides（隐式推导指引）。
* User-defined Deduction Guides（用户定义推导指引）。
* Deduction Guide 的语法。
* 构造函数与模板参数推导。
* 推导失败的情况。
* 多个推导指引之间的选择。

### 5.4.3 CTAD 实际应用

* `std::pair`。
* `std::tuple`。
* `std::array`。
* `std::vector`。
* `std::lock_guard`。
* 自定义类模板。
* CTAD 与 `auto` 的区别。

---

## 5.5 非类型模板参数推导

### 5.5.1 `auto` Non-type Template Parameters

* Non-type Template Parameters（非类型模板参数）。
* C++17 `template<auto N>`。
* 自动推导非类型模板参数。
* 整数、枚举及指针等模板实参。
* 模板参数类型推导规则。

### 5.5.2 实际应用

* 编译期常量模板。
* 通用数组长度模板。
* 不同类型常量的统一处理。
* 与 C++11 非类型模板参数的区别。

---

## 5.6 内联变量

### 5.6.1 Inline Variables 基础

* C++17 引入 Inline Variables 的原因。
* Inline Function 回顾。
* `inline` 变量。
* One Definition Rule（ODR）。
* 多个翻译单元中的变量定义。
* Header-only Library 的设计。

### 5.6.2 Inline Static Data Members

* Inline Static Data Members。
* 类内静态成员变量初始化。
* `static constexpr` 成员变量。
* 避免类外重复定义。
* Inline Variables 与普通静态成员变量的区别。

### 5.6.3 实际应用

* 头文件中的全局常量。
* 模板类静态变量。
* Header-only Library。
* 单例与共享状态设计。

---

## 5.7 保证拷贝消除

### 5.7.1 Copy Elision 基础

* Copy Elision（拷贝消除）。
* Return Value Optimization（RVO）。
* Named Return Value Optimization（NRVO）。
* 临时对象的构造。
* 返回对象时的拷贝与移动。

### 5.7.2 C++17 保证拷贝消除

* Prvalue（纯右值）的新语义。
* Guaranteed Copy Elision。
* 同类型纯右值直接初始化目标对象。
* 不再要求拷贝构造函数或移动构造函数。
* C++11/14 与 C++17 的差异。

### 5.7.3 实际应用

* 按值返回大型对象。
* 返回不可拷贝、不可移动对象。
* 工厂函数（Factory Function）。
* 临时对象生命周期。
* RVO 与 NRVO 的区别。
* 为什么 NRVO 仍然不是普遍意义上的强制保证。

---

## 5.8 嵌套命名空间

### 5.8.1 Nested Namespace Syntax

* 传统嵌套命名空间写法。
* C++17 简化命名空间定义。
* `namespace A::B::C {}`。
* 命名空间层次结构。
* 命名空间作用域。

### 5.8.2 实际应用

* 大型项目命名空间组织。
* Library Namespace Design。
* 减少代码重复。
* 与匿名命名空间的区别。

---

## 5.9 Lambda 表达式扩展

### 5.9.1 `constexpr` Lambda

* C++17 constexpr Lambda。
* Lambda 的编译期求值。
* constexpr Callable。
* 编译期计算。
* 与 C++14 Lambda 的区别。

### 5.9.2 `*this` 捕获

* C++11 `[this]`。
* C++17 `[*this]`。
* 按值捕获当前对象。
* 按引用访问当前对象。
* 对象生命周期与 Lambda。
* 异步任务中的对象捕获安全性。

---

## 5.10 属性扩展

### 5.10.1 `[[nodiscard]]`

* `[[nodiscard]]` 属性。
* 忽略返回值时的编译器诊断。
* 函数返回值检查。
* 类类型的 `nodiscard`。
* API 设计中的应用。

### 5.10.2 `[[maybe_unused]]`

* `[[maybe_unused]]` 属性。
* 抑制未使用变量警告。
* 条件编译场景。
* 跨平台代码中的应用。

### 5.10.3 `[[fallthrough]]`

* `switch` 中的隐式贯穿。
* `[[fallthrough]]` 属性。
* 明确表达有意贯穿。
* 避免编译器警告。

---

## 5.11 其他语言层面变化

### 5.11.1 `noexcept` 成为函数类型的一部分

* C++11 `noexcept` 回顾。
* C++17 函数类型变化。
* 函数指针与异常说明。
* 函数重载与 `noexcept` 的关系。
* `noexcept` 对类型系统的影响。

### 5.11.2 求值顺序规则

* C++17 函数参数求值顺序变化。
* 函数对象表达式与参数求值。
* `a = b` 的求值顺序。
* `a[b]` 的求值顺序。
* `a << b` 的求值顺序。
* 与 C++11/14 的差异。
* Sequencing Rules。

### 5.11.3 其他语言变化

* `register` 关键字不再具有原有的存储类说明符作用。
* 三字符组（Trigraphs）移除。
* Dynamic Exception Specifications 移除。
* 对齐内存分配（Over-aligned Dynamic Allocation）。
* `__has_include` 预处理器特性。

---

# 第二部分：C++17 标准库新增特性

## 5.12 可选值类型

### 5.12.1 Optional 基础

* Optional Value（可选值）。
* `std::optional<T>`。
* 为什么需要 Optional。
* Optional 与空指针的区别。
* Optional 与异常处理的区别。
* Optional 与返回错误码的区别。

### 5.12.2 Optional 基本操作

* `std::nullopt`。
* `std::make_optional()`。
* `has_value()`。
* `value()`。
* `value_or()`。
* `reset()`。
* `emplace()`。
* `operator*`。
* `operator->`。
* `operator bool()`。

### 5.12.3 Optional 与对象生命周期

* In-place Construction（原位构造）。
* Optional 对象的生命周期。
* Copy 与 Move。
* 空状态与有值状态。
* 异常行为。
* Optional 与资源管理。

### 5.12.4 Optional 实际应用

* 查找函数返回值。
* 数据库查询结果。
* 配置参数。
* 解析结果。
* 缺失值表达。
* API 返回值设计。

---

## 5.13 类型安全联合体

### 5.13.1 Variant 基础

* Discriminated Union（带判别标记的联合体）。
* `std::variant<Types...>`。
* 为什么需要 Variant。
* Variant 与传统 `union` 的区别。
* Variant 与继承多态的区别。
* Type-safe Union。

### 5.13.2 Variant 基本操作

* `std::get<T>()`。
* `std::get<N>()`。
* `std::get_if<T>()`。
* `std::holds_alternative<T>()`。
* `std::variant_size`。
* `std::variant_alternative`。
* `std::monostate`。
* `std::visit()`。

### 5.13.3 Variant 的状态与异常

* Active Alternative（当前活动类型）。
* `valueless_by_exception()`。
* `index()`。
* 类型切换。
* Copy 与 Move。
* Variant 的异常安全性。

### 5.13.4 Visitor 模式

* Visitor Pattern（访问者模式）。
* `std::visit()`。
* Generic Visitor。
* Overloaded Lambda Pattern。
* 多类型访问。
* Variant 与 Lambda。
* Variant 与模式匹配（Pattern Matching）的关系。

### 5.13.5 Variant 实际应用

* 表达式语法树。
* JSON Value。
* 网络协议消息类型。
* 状态机。
* 不同数据类型的统一处理。

---

## 5.14 类型擦除容器

### 5.14.1 Any 基础

* Type Erasure（类型擦除）。
* `std::any`。
* 存储任意可复制类型。
* Any 与 `void*` 的区别。
* Any 与 Variant 的区别。

### 5.14.2 Any 基本操作

* `std::any_cast<T>()`。
* `has_value()`。
* `type()`。
* `reset()`。
* `emplace()`。
* `std::make_any()`。
* `std::bad_any_cast`。

### 5.14.3 Any 的实现与应用

* Type Erasure 的基本思想。
* 内部对象存储。
* Small Object Optimization（小对象优化）。
* 动态类型检查。
* 通用数据容器。
* 配置与属性系统。

---

## 5.15 字符串视图

### 5.15.1 String View 基础

* `std::string_view`。
* Non-owning View（非拥有型视图）。
* String Ownership（字符串所有权）。
* String View 与 `std::string` 的区别。
* String View 与 `const char*` 的区别。
* 不分配内存的字符串访问。

### 5.15.2 String View 基本操作

* `data()`。
* `size()`。
* `length()`。
* `empty()`。
* `substr()`。
* `find()`。
* `remove_prefix()`。
* `remove_suffix()`。
* `compare()`。
* `operator[]`。

### 5.15.3 生命周期与安全性

* Dangling View（悬空视图）。
* 临时字符串问题。
* 生命周期管理。
* 不拥有底层内存的含义。
* `std::string` 与 String View 转换。
* API 参数设计。

### 5.15.4 String View 实际应用

* 字符串解析。
* 高性能字符串接口。
* 日志系统。
* 网络协议解析。
* 避免不必要的字符串复制。
* 零拷贝设计基础。

---

## 5.16 文件系统库

### 5.16.1 Filesystem 基础

* C++17 标准文件系统库。
* `std::filesystem` 命名空间。
* `std::filesystem::path`。
* Path（路径）的概念。
* Native Format（本地路径格式）。
* POSIX 与 Windows 路径差异。

### 5.16.2 路径操作

* `path::filename()`。
* `path::parent_path()`。
* `path::extension()`。
* `path::stem()`。
* `path::root_path()`。
* `path::is_absolute()`。
* `path::is_relative()`。
* `path::lexically_normal()`。
* 路径拼接运算符 `/`。

### 5.16.3 文件与目录操作

* `exists()`。
* `is_regular_file()`。
* `is_directory()`。
* `create_directory()`。
* `create_directories()`。
* `remove()`。
* `remove_all()`。
* `copy()`。
* `rename()`。
* `file_size()`。
* `last_write_time()`。

### 5.16.4 目录遍历

* `directory_iterator`。
* `recursive_directory_iterator`。
* 目录遍历。
* 递归目录搜索。
* 文件过滤。
* 目录项（Directory Entry）。

### 5.16.5 文件系统错误处理

* `std::error_code`。
* `std::filesystem::filesystem_error`。
* Exception-based API。
* Non-throwing API。
* 跨平台文件系统处理。

### 5.16.6 Filesystem 实际应用

* 文件搜索工具。
* 目录同步。
* 文件备份。
* 文件监控基础。
* 路径管理。
* 跨平台文件操作。

---

## 5.17 可调用对象统一调用

### 5.17.1 `std::invoke`

* C++17 `std::invoke`。
* Unified Invocation（统一调用机制）。
* Function Pointer。
* Function Object。
* Lambda。
* Member Function Pointer。
* Member Object Pointer。

### 5.17.2 成员函数指针调用

* 普通对象调用。
* 对象指针调用。
* `std::reference_wrapper` 调用。
* 成员函数参数传递。
* 成员数据访问。
* `std::invoke` 的调用规则。

### 5.17.3 `std::invoke_result`

* `std::invoke_result`。
* `std::invoke_result_t`。
* 调用结果类型推导。
* 替代 `std::result_of`。
* 与模板编程结合。

### 5.17.4 `std::apply`

* `std::apply()`。
* Tuple Unpacking（元组解包）。
* Tuple 参数展开。
* Lambda 与 Tuple。
* `std::invoke` 与 `std::apply` 的关系。

---

## 5.18 函数式工具扩展

### 5.18.1 `std::not_fn`

* `std::not_fn()`。
* 对 Callable 结果取反。
* 替代 `std::not1`、`std::not2` 的使用场景。
* Predicate Composition（谓词组合）。

### 5.18.2 可调用性类型检查

* `std::is_invocable`。
* `std::is_invocable_r`。
* `std::is_nothrow_invocable`。
* `std::is_nothrow_invocable_r`。
* `_v` 变量模板形式。
* `std::invoke_result`。
* Callable Type Constraints。

### 5.18.3 其他工具

* `std::bool_constant`。
* `std::conjunction`。
* `std::disjunction`。
* `std::negation`。
* `std::void_t`。
* Detection Idiom（检测惯用法）。

---

## 5.19 字节类型

### 5.19.1 Byte 基础

* `std::byte`。
* Byte 与 Character 的区别。
* Byte 与 Integer 的区别。
* 类型安全的字节表示。
* `std::byte` 的设计目的。

### 5.19.2 Byte 操作

* `std::to_integer<T>()`。
* `operator&`。
* `operator|`。
* `operator^`。
* `operator~`。
* `operator<<`。
* `operator>>`。
* `std::byte` 与位操作。

### 5.19.3 实际应用

* 二进制数据处理。
* 网络协议。
* 文件格式解析。
* 内存操作。
* Binary Buffer。

---

## 5.20 内存资源

### 5.20.1 PMR 基础

* PMR（Polymorphic Memory Resources）。
* `std::pmr` 命名空间。
* `std::pmr::memory_resource`。
* Polymorphic Allocator。
* Runtime Polymorphism in Allocation。
* PMR 的设计目的。
* 与传统 Allocator 的区别。

### 5.20.2 Memory Resource 类型

* `std::pmr::new_delete_resource()`。
* `std::pmr::null_memory_resource()`。
* `std::pmr::get_default_resource()`。
* `std::pmr::set_default_resource()`。
* `std::pmr::monotonic_buffer_resource`。
* `std::pmr::unsynchronized_pool_resource`。
* `std::pmr::synchronized_pool_resource`。

### 5.20.3 PMR 容器

* `std::pmr::vector`。
* `std::pmr::string`。
* `std::pmr::map`。
* `std::pmr::unordered_map`。
* `std::pmr::list`。
* PMR 容器与普通 STL 容器的区别。
* Runtime Memory Resource Selection。

### 5.20.4 PMR 实际应用

* 减少动态内存分配。
* 内存池（Memory Pool）。
* Arena Allocation。
* 高频对象分配。
* 游戏引擎内存管理。
* 低延迟系统内存管理。
* PMR 与线程安全。

---

## 5.21 并发标准库扩展

### 5.21.1 共享互斥锁

* `std::shared_mutex`。
* Shared Lock（共享锁）。
* Exclusive Lock（独占锁）。
* `lock_shared()`。
* `unlock_shared()`。
* `try_lock_shared()`。
* 读写锁（Reader-Writer Lock）。
* `std::shared_timed_mutex`。

### 5.21.2 `std::shared_lock`

* `std::shared_lock`。
* 共享锁 RAII 管理。
* `std::shared_lock` 与 `std::unique_lock`。
* 读多写少场景。
* Shared Lock 的生命周期。

### 5.21.3 `std::scoped_lock`

* `std::scoped_lock`。
* 多 Mutex 同时加锁。
* Deadlock Avoidance。
* 与 `std::lock_guard` 的区别。
* 多锁管理的 RAII 机制。

### 5.21.4 并发算法

* Parallel Algorithms 的设计目的。
* Execution Policies（执行策略）。
* `<execution>`。

执行策略：

* `std::execution::seq`。
* `std::execution::par`。
* `std::execution::par_unseq`。

相关算法：

* `std::for_each`。
* `std::sort`。
* `std::transform`。
* `std::reduce`。
* `std::transform_reduce`。
* `std::inclusive_scan`。
* `std::exclusive_scan`。
* `std::for_each_n`。
* `std::merge`。
* `std::find`。

### 5.21.5 并行算法设计与限制

* Sequential Execution。
* Parallel Execution。
* Vectorized Execution。
* Data Race。
* Iterator Requirements。
* 并行任务开销。
* 任务粒度（Task Granularity）。
* 负载均衡（Load Balancing）。
* 并行算法与线程池。

---

## 5.22 容器与算法扩展

### 5.22.1 关联容器节点操作

* Node Handle（节点句柄）。
* `extract()`。
* `merge()`。
* `insert(node_handle)`。
* `std::map` 节点操作。
* `std::set` 节点操作。
* `unordered_map` 节点操作。
* 避免不必要的元素复制。
* Node Handle 与容器所有权。

### 5.22.2 关联容器新增接口

* `try_emplace()`。
* `insert_or_assign()`。
* `merge()`。
* `extract()`。
* 延迟构造（Lazy Construction）。
* 避免不必要的 mapped value 构造。

### 5.22.3 容器通用接口

* `std::size()`。
* `std::data()`。
* `std::empty()`。
* `std::as_const()`。
* `std::begin()`。
* `std::end()`。
* 通用容器访问接口。

### 5.22.4 算法扩展

* `std::clamp()`。
* `std::gcd()`。
* `std::lcm()`。
* `std::sample()`。
* `std::reduce()`。
* `std::transform_reduce()`。
* `std::inclusive_scan()`。
* `std::exclusive_scan()`。
* `std::for_each_n()`。
* `std::size()`。

---

## 5.23 数值与类型工具扩展

### 5.23.1 数值转换

* `std::to_chars()`。
* `std::from_chars()`。
* `std::chars_format`。
* `std::errc`。
* 高性能整数转换。
* Locale-independent Conversion（与区域设置无关的转换）。

### 5.23.2 数值工具

* `std::clamp()`。
* `std::gcd()`。
* `std::lcm()`。
* `std::byte` 位运算。
* 数值范围控制。
* 整数最大公约数与最小公倍数。

### 5.23.3 类型工具扩展

* `std::has_unique_object_representations`。
* `std::is_aggregate`。
* `std::is_invocable`。
* `std::is_swappable`。
* `std::is_nothrow_swappable`。
* `std::void_t`。
* `std::launder()`。
* `std::hardware_destructive_interference_size`。
* `std::hardware_constructive_interference_size`。

---

## 5.24 其他标准库扩展

### 5.24.1 时间库扩展

* `std::chrono::floor()`。
* `std::chrono::ceil()`。
* `std::chrono::round()`。
* `std::chrono::abs()`。
* 时间精度转换。

### 5.24.2 异常处理扩展

* `std::uncaught_exceptions()`。
* `std::uncaught_exceptions()` 与 `std::uncaught_exception()` 的区别。
* 异常传播状态检查。
* RAII 与异常安全。

### 5.24.3 内存与对象生命周期工具

* `std::launder()`。
* `std::destroy_at()`。
* `std::destroy()`。
* `std::destroy_n()`。
* `std::uninitialized_construct_using_allocator()`。
* `std::align()`。
* 对象生命周期管理。

---

# 第三部分：C++17 标准演进与综合应用

## 5.25 C++17 与前代标准的区别

### 5.25.1 语言特性对比

* C++11：右值引用、移动语义、Lambda、可变参数模板。
* C++14：泛型 Lambda、初始化捕获、`decltype(auto)`。
* C++17：`if constexpr`、Fold Expressions、Structured Bindings。
* C++17：CTAD、Inline Variables、Guaranteed Copy Elision。

### 5.25.2 标准库对比

* C++11：智能指针、线程库、Future、Chrono。
* C++14：`make_unique`、`shared_timed_mutex` 等扩展。
* C++17：Optional、Variant、Any、String View。
* C++17：Filesystem、Invoke、Apply、PMR。
* C++17：并行算法与关联容器节点操作。

### 5.25.3 兼容性变化

* C++17 移除的语言特性。
* C++17 移除的标准库组件。
* `std::auto_ptr` 移除。
* `std::random_shuffle` 移除。
* Dynamic Exception Specifications 移除。
* 旧代码迁移注意事项。

---

## 5.26 C++17 实际工程应用

### 5.26.1 API 设计

* 使用 `std::optional` 表达可能缺失的结果。
* 使用 `std::variant` 表达多种可能类型。
* 使用 `std::string_view` 设计字符串参数接口。
* 使用 `std::invoke` 构建通用 Callable 接口。
* 使用 CTAD 简化模板类接口。

### 5.26.2 高性能编程

* `std::string_view` 减少字符串复制。
* PMR 减少动态内存分配。
* `std::to_chars` 与 `std::from_chars`。
* Parallel Algorithms。
* Node Handle 减少容器元素迁移成本。
* Guaranteed Copy Elision。

### 5.26.3 泛型编程

* `if constexpr`。
* Fold Expressions。
* `std::invoke`。
* `std::invoke_result`。
* Type Traits。
* `std::void_t`。
* CTAD。
* Variadic Templates。

### 5.26.4 并发与系统编程

* `std::shared_mutex`。
* `std::shared_lock`。
* `std::scoped_lock`。
* Parallel Algorithms。
* PMR 内存资源。
* False Sharing。
* Cache-aware Memory Allocation。

---

## 5.27 C++17 新特性总结

### 5.27.1 语言特性索引

| 分类 | 主要特性 |
| --- | --- |
| 编译期控制 | `if constexpr` |
| 模板编程 | Fold Expressions |
| 类型访问 | Structured Bindings |
| 模板推导 | CTAD、`template<auto>` |
| 变量定义 | Inline Variables |
| 对象构造 | Guaranteed Copy Elision |
| 命名空间 | Nested Namespace Definitions |
| Lambda | `constexpr` Lambda、`[*this]` |
| 属性 | `nodiscard`、`maybe_unused`、`fallthrough` |
| 类型系统 | `noexcept` 函数类型 |
| 求值规则 | Sequencing Rules |

### 5.27.2 标准库特性索引

| 分类 | 主要组件 |
| --- | --- |
| 可选值 | `std::optional` |
| 类型联合 | `std::variant` |
| 类型擦除 | `std::any` |
| 字符串 | `std::string_view` |
| 文件系统 | `std::filesystem` |
| Callable | `std::invoke`、`std::not_fn` |
| Tuple | `std::apply` |
| 类型工具 | `std::invoke_result`、`std::void_t` |
| 字节处理 | `std::byte` |
| 内存管理 | PMR |
| 并发 | `shared_mutex`、`scoped_lock` |
| 并行算法 | Execution Policies |
| 容器 | Node Handle、`try_emplace` |
| 数值 | `gcd`、`lcm`、`clamp` |
| 字符转换 | `to_chars`、`from_chars` |

### 5.27.3 C++11 → C++14 → C++17 → C++20

* C++11：现代 C++ 的基础设施。
* C++14：完善语言与标准库。
* C++17：增强类型系统、泛型编程和标准库。
* C++20：Concepts、Ranges、Coroutines、Modules、改进的 constexpr 和并发工具。


---

## 导航

⬅️ 上一节：[4 C++11 标准库新增特性](4_c++11_std_new_concepts/4.00_介绍.md)
⏺️ 当前节：[5 C++17 新增特性](5_c++17_new_concepts.md)
➡️ 下一节：[6 c++17 std new concepts](6_c++17_std_new_concepts/6.0_介绍.md)
⬆️ 返回上级：[my note](0_大纲.md)
↕️ 教材名称：[my note](0_大纲.md)
🆗 本教材采用中英双语编写，markdown格式
