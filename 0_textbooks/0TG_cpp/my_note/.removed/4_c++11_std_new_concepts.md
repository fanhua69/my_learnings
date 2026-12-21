# 4 C++11 标准库新增特性（C++11 Standard Library New Features）

**介绍（Introduction）**：

C++11 不仅扩展了 C++ 语言本身，还对标准库（Standard Library）进行了大规模升级，引入了大量新的类、函数、算法和工具。

其中最重要的变化包括：

- 智能指针（Smart Pointers）：自动管理动态资源生命周期。
- 并发编程（Concurrency）：提供标准化的线程、互斥锁、条件变量和原子操作。
- 函数式编程（Functional Programming）：提供 `std::function`、`std::bind`、`std::reference_wrapper` 等工具。
- 异步任务（Asynchronous Programming）：提供 `std::async`、`std::future`、`std::promise` 和 `std::packaged_task`。
- 容器扩展（Container Extensions）：引入 `std::array`、`std::forward_list`、`std::unordered_map` 等。
- 类型工具（Type Utilities）：提供 `std::tuple`、`std::type_traits`、`std::ratio` 等。
- 时间与随机数（Time and Random）：引入标准时间库和随机数生成框架。

本章按照功能分类，介绍 C++11 标准库的重要组件、设计目的、使用方法及其底层机制。

---

## 4.1 智能指针（Smart Pointers）

### 4.1.1 智能指针概述

- Resource Management（资源管理）。
- RAII（Resource Acquisition Is Initialization）。
- Ownership（所有权）。
- Automatic Resource Management（自动资源管理）。
- 智能指针与裸指针（Raw Pointer）的区别。
- C++11 智能指针体系。

### 4.1.2 `std::unique_ptr`

- `unique_ptr` 的设计目的。
- Exclusive Ownership（独占所有权）。
- `unique_ptr` 的创建与初始化。
- `std::make_unique`：C++14 引入。
- Move-only Semantics（仅移动语义）。
- `std::move` 与所有权转移。
- `release()`。
- `reset()`。
- `get()`。
- 自定义删除器（Custom Deleter）。
- 数组形式的 `unique_ptr`。
- `unique_ptr` 与裸指针的所有权关系。

### 4.1.3 `std::shared_ptr`

- Shared Ownership（共享所有权）。
- Reference Counting（引用计数）。
- Control Block（控制块）。
- `use_count()`。
- `get()`。
- `reset()`。
- `unique()`。
- `std::make_shared`。
- `shared_ptr` 的拷贝与移动。
- 自定义删除器。
- 多线程环境下的引用计数安全性。
- 循环引用（Circular Reference）。

### 4.1.4 `std::weak_ptr`

- Weak Ownership（弱所有权）。
- `weak_ptr` 与 `shared_ptr` 的关系。
- 为什么需要 `weak_ptr`。
- `lock()`。
- `expired()`。
- `reset()`。
- 解决循环引用问题。
- Observer Pattern（观察者模式）中的应用。

### 4.1.5 智能指针的设计与使用原则

- `unique_ptr` 与 `shared_ptr` 的选择。
- 避免不必要的共享所有权。
- 避免裸指针所有权混乱。
- 智能指针与对象生命周期。
- 智能指针的性能开销。
- 智能指针与自定义资源管理。

---

## 4.2 函数式编程工具（Functional Programming Utilities）

### 4.2.1 `std::function`

- Callable（可调用对象）的概念。
- Function Pointer（函数指针）。
- Function Object（函数对象）。
- Lambda Expression（Lambda 表达式）。
- `std::function` 的类型擦除（Type Erasure）。
- `std::function` 的基本用法。
- `std::function` 的模板参数。
- `std::function` 的拷贝构造要求。
- CopyConstructible 限制。
- `std::function` 与 Lambda 的关系。
- `std::function` 与函数指针的区别。
- `std::function` 的性能开销。

### 4.2.2 `std::bind`

- `std::bind` 的设计目的。
- 绑定函数参数。
- 参数重排（Argument Reordering）。
- 参数占位符（Placeholders）。
- `std::placeholders::_1`、`_2` 等。
- 部分参数绑定（Partial Function Application）。
- `std::bind` 与 Lambda 的区别。
- `std::bind` 的参数存储与复制行为。
- `std::bind` 与引用包装器。

### 4.2.3 `std::reference_wrapper`

- `std::ref()`。
- `std::cref()`。
- Reference Wrapper（引用包装器）。
- 为什么 `std::bind` 需要 `std::ref`。
- 引用包装器与普通引用的区别。
- `std::reference_wrapper` 与容器。
- `std::reference_wrapper` 与 `std::function`。

### 4.2.4 Callable 与统一调用机制

- Callable Types（可调用类型）。
- Function Pointer。
- Member Function Pointer。
- Function Object。
- Lambda。
- `std::function`。
- C++17 `std::invoke`。
- C++17 `std::apply`。

---

## 4.3 异步任务与线程间通信（Asynchronous Tasks and Communication）

### 4.3.1 `std::future`

- Future（未来结果）的概念。
- 异步结果（Asynchronous Result）。
- `std::future<T>`。
- `get()`。
- `wait()`。
- `wait_for()`。
- `wait_until()`。
- `valid()`。
- Future 的一次性获取特性。
- Future 与线程间结果传递。

### 4.3.2 `std::promise`

- Promise/Future 模型。
- `std::promise<T>`。
- `set_value()`。
- `set_exception()`。
- `get_future()`。
- Promise 与 Future 的关系。
- 线程之间传递结果。
- 异常跨线程传播。

### 4.3.3 `std::shared_future`

- Shared Future（共享未来结果）。
- `std::future` 与 `std::shared_future` 的区别。
- `share()`。
- 多个消费者读取同一个异步结果。
- 多线程结果共享。

### 4.3.4 `std::packaged_task`

- Packaged Task（封装任务）。
- `std::packaged_task<R(Args...)>`。
- 将 Callable 包装为异步任务。
- `get_future()`。
- `operator()`。
- `reset()`。
- Move-only 特性。
- Packaged Task 与 Future 的关系。
- 与线程池（Thread Pool）的结合。

### 4.3.5 `std::async`

- Asynchronous Execution（异步执行）。
- `std::async()`。
- `std::launch::async`。
- `std::launch::deferred`。
- 默认启动策略。
- `std::async` 与 `std::thread` 的区别。
- 返回值与异常传播。
- Future 析构与任务生命周期。
- `std::async` 的适用场景与局限。

### 4.3.6 异步任务组件之间的关系

- Promise/Future 模型。
- Async/Future 模型。
- Packaged Task/Future 模型。
- 任务提交与任务执行。
- 结果传递与异常传递。
- 异步任务与线程池。

---

## 4.4 并发编程（Concurrency）

### 4.4.1 `std::thread`

- Thread（线程）的概念。
- `std::thread`。
- 创建线程。
- 传递函数参数。
- Lambda 线程任务。
- 成员函数作为线程入口。
- `join()`。
- `detach()`。
- `joinable()`。
- 线程对象生命周期。
- `std::thread` 析构行为。
- `std::thread` 的移动语义。

### 4.4.2 `std::this_thread`

- `std::this_thread::get_id()`。
- `std::this_thread::sleep_for()`。
- `std::this_thread::sleep_until()`。
- `std::this_thread::yield()`。
- 当前线程操作。

### 4.4.3 互斥锁（Mutex）

- Race Condition（竞争条件）。
- Critical Section（临界区）。
- Mutual Exclusion（互斥）。
- `std::mutex`。
- `lock()`。
- `unlock()`。
- `try_lock()`。
- `std::recursive_mutex`。
- `std::timed_mutex`。
- `std::recursive_timed_mutex`。

### 4.4.4 锁管理器（Lock Wrappers）

- `std::lock_guard`。
- `std::unique_lock`。
- `std::defer_lock`。
- `std::try_to_lock`。
- `std::adopt_lock`。
- `std::lock()`。
- `std::try_lock()`。
- 多锁同时获取。
- Deadlock（死锁）及其预防。

### 4.4.5 条件变量（Condition Variables）

- Condition Variable（条件变量）。
- `std::condition_variable`。
- `std::condition_variable_any`。
- `wait()`。
- `wait_for()`。
- `wait_until()`。
- `notify_one()`。
- `notify_all()`。
- Predicate（谓词）版本的 `wait()`。
- Spurious Wakeup（虚假唤醒）。
- Lost Wakeup（丢失唤醒）。
- Producer-Consumer Problem（生产者消费者问题）。
- Condition Variable 与 Mutex 的协作机制。

### 4.4.6 原子操作（Atomic Operations）

- Atomic Operation（原子操作）。
- `std::atomic<T>`。
- `load()`。
- `store()`。
- `exchange()`。
- `compare_exchange_weak()`。
- `compare_exchange_strong()`。
- `fetch_add()`。
- `fetch_sub()`。
- `fetch_and()`。
- `fetch_or()`。
- `fetch_xor()`。
- `is_lock_free()`。

### 4.4.7 内存序（Memory Ordering）

- Memory Model（内存模型）。
- Memory Ordering（内存序）。
- `std::memory_order_relaxed`。
- `std::memory_order_consume`。
- `std::memory_order_acquire`。
- `std::memory_order_release`。
- `std::memory_order_acq_rel`。
- `std::memory_order_seq_cst`。
- Happens-before Relationship（先行发生关系）。
- Synchronizes-with Relationship（同步关系）。
- Release-Acquire 模式。
- Sequential Consistency（顺序一致性）。
- 原子操作与普通内存访问的区别。

### 4.4.8 原子标志（Atomic Flag）

- `std::atomic_flag`。
- `ATOMIC_FLAG_INIT`。
- `test_and_set()`。
- `clear()`。
- 使用 Atomic Flag 实现 Spinlock（自旋锁）。
- Spinlock 与 Mutex 的区别。

### 4.4.9 并发编程综合应用

- Producer-Consumer Queue。
- Thread-safe Queue。
- Shared State。
- Thread Synchronization。
- Lock-based Programming。
- Lock-free Programming 基础。
- False Sharing（伪共享）。
- Priority Inversion（优先级反转）。

### 4.4.10 C++11 与后续并发标准的演进

- C++11：`std::thread`、Mutex、Condition Variable、Atomic。
- C++14：并发库的进一步完善。
- C++17：`std::shared_mutex`、Parallel Algorithms。
- C++20：`std::jthread`、Semaphore、Latch、Barrier、Atomic Wait/Notify。
- C++26：进一步扩展并发与同步工具。

---

## 4.5 新增容器（New Containers）

### 4.5.1 `std::array`

- 固定大小数组（Fixed-size Array）。
- `std::array<T, N>`。
- 与 C-style Array 的区别。
- `size()`。
- `at()`。
- `data()`。
- `begin()`、`end()`。
- `fill()`。
- `swap()`。
- `std::array` 与 `std::vector` 的区别。

### 4.5.2 `std::forward_list`

- 单向链表（Singly Linked List）。
- `std::forward_list<T>`。
- `push_front()`。
- `pop_front()`。
- `insert_after()`。
- `erase_after()`。
- `before_begin()`。
- 与 `std::list` 的区别。
- 内存开销与性能特征。

### 4.5.3 无序关联容器（Unordered Associative Containers）

- Hash Table（哈希表）。
- Hash Function（哈希函数）。
- Collision（哈希冲突）。
- Bucket（桶）。
- Load Factor（负载因子）。
- Rehash（重新哈希）。

主要容器：

- `std::unordered_set`。
- `std::unordered_multiset`。
- `std::unordered_map`。
- `std::unordered_multimap`。

相关接口：

- `insert()`。
- `emplace()`。
- `find()`。
- `count()`。
- `erase()`。
- `bucket_count()`。
- `load_factor()`。
- `max_load_factor()`。
- `rehash()`。
- `reserve()`。

### 4.5.4 容器的扩展与现代化

- `emplace()`。
- `emplace_back()`。
- `emplace_front()`。
- Rvalue Reference 与容器插入。
- Move-aware Containers（支持移动语义的容器）。
- Allocator 与容器内存管理。

---

## 4.6 Tuple 与类型工具（Tuple and Type Utilities）

### 4.6.1 `std::tuple`

- Tuple（元组）的概念。
- `std::tuple<Types...>`。
- `std::make_tuple()`。
- `std::get<N>()`。
- `std::tuple_size`。
- `std::tuple_element`。
- `std::tie()`。
- `std::ignore`。
- `std::forward_as_tuple()`。
- Tuple 的比较操作。
- Tuple 与 Pair 的区别。

### 4.6.2 Type Traits

- Type Traits（类型特征）的概念。
- `std::is_same`。
- `std::is_integral`。
- `std::is_floating_point`。
- `std::is_pointer`。
- `std::is_reference`。
- `std::is_const`。
- `std::is_volatile`。
- `std::is_base_of`。
- `std::is_convertible`。
- `std::is_constructible`。
- `std::enable_if`。
- `std::conditional`。
- `std::remove_reference`。
- `std::remove_const`。
- `std::decay`。
- Type Traits 与模板元编程。

### 4.6.3 类型操作工具（Type Utilities）

- `std::declval`。
- `std::result_of`。
- `std::common_type`。
- `std::underlying_type`。
- `std::alignment_of`。
- `std::is_trivially_copyable`。
- `std::is_nothrow_move_constructible`。

### 4.6.4 `std::ratio`

- Compile-time Rational Arithmetic（编译期有理数运算）。
- `std::ratio`。
- `std::ratio_add`。
- `std::ratio_subtract`。
- `std::ratio_multiply`。
- `std::ratio_divide`。
- `std::ratio_equal`。
- `std::ratio_less`。
- `std::ratio_greater`。

---

## 4.7 时间库（Chrono Library）

### 4.7.1 时间基本概念

- Duration（时间段）。
- Time Point（时间点）。
- Clock（时钟）。
- Tick（时钟刻度）。
- Clock Resolution（时钟分辨率）。

### 4.7.2 `std::chrono::duration`

- `std::chrono::duration`。
- `std::chrono::seconds`。
- `std::chrono::milliseconds`。
- `std::chrono::microseconds`。
- `std::chrono::nanoseconds`。
- Duration Conversion。
- `duration_cast()`。
- 时间单位转换。

### 4.7.3 `std::chrono::time_point`

- `std::chrono::time_point`。
- `time_since_epoch()`。
- `time_point_cast()`。
- 时间点之间的运算。
- 时间点与时间段的关系。

### 4.7.4 Clock 类型

- `std::chrono::system_clock`。
- `std::chrono::steady_clock`。
- `std::chrono::high_resolution_clock`。
- Wall Clock 与 Monotonic Clock。
- `now()`。
- 不同 Clock 的使用场景。

### 4.7.5 Chrono 的实际应用

- 程序执行时间测量。
- 延时操作。
- 超时控制。
- 性能基准测试。
- 多线程等待与超时。
- C++11 Chrono 与后续标准扩展。

---

## 4.8 随机数库（Random Number Library）

### 4.8.1 随机数生成基础

- Random Number Generation。
- Random Number Engine。
- Random Number Distribution。
- Seed（随机种子）。
- Pseudo-random Number（伪随机数）。

### 4.8.2 随机数引擎（Random Number Engines）

- `std::default_random_engine`。
- `std::mt19937`。
- `std::mt19937_64`。
- `std::minstd_rand`。
- `std::random_device`。
- `seed()`。
- `std::seed_seq`。

### 4.8.3 随机数分布（Random Distributions）

- `std::uniform_int_distribution`。
- `std::uniform_real_distribution`。
- `std::normal_distribution`。
- `std::bernoulli_distribution`。
- `std::binomial_distribution`。
- `std::poisson_distribution`。
- `std::exponential_distribution`。

### 4.8.4 随机数库的实际应用

- 模拟随机事件。
- Monte Carlo Simulation（蒙特卡洛模拟）。
- 随机抽样。
- 游戏随机数。
- 随机测试数据生成。
- 随机数质量与安全性。

---

## 4.9 正则表达式库（Regular Expression Library）

### 4.9.1 正则表达式基础

- Regular Expression（正则表达式）。
- Pattern Matching（模式匹配）。
- Character Class（字符类）。
- Quantifier（量词）。
- Group（分组）。
- Anchor（锚点）。

### 4.9.2 `std::regex`

- `std::regex`。
- `std::regex_constants`。
- `std::regex::ECMAScript`。
- `std::regex::icase`。
- `std::regex::optimize`。

### 4.9.3 正则匹配操作

- `std::regex_match()`。
- `std::regex_search()`。
- `std::regex_replace()`。
- `std::regex_iterator`。
- `std::regex_token_iterator`。

### 4.9.4 匹配结果处理

- `std::smatch`。
- `std::cmatch`。
- `std::match_results`。
- `std::sub_match`。
- 捕获组（Capturing Groups）。
- 匹配结果提取。

### 4.9.5 正则表达式的实际应用

- 字符串验证。
- 日志解析。
- 文本搜索。
- 文本替换。
- 简单数据提取。
- 性能与复杂度问题。

---

## 4.10 数值算法与数学工具（Numerical Algorithms and Mathematical Utilities）

### 4.10.1 数值计算工具

- `std::complex`。
- `std::valarray`。
- `std::numeric_limits`。
- `std::fma`。
- `std::nextafter`。
- `std::nexttoward`。

### 4.10.2 数学函数扩展

- `std::acosh()`。
- `std::asinh()`。
- `std::atanh()`。
- `std::cbrt()`。
- `std::hypot()`。
- `std::round()`。
- `std::lround()`。
- `std::llround()`。
- `std::trunc()`。
- `std::remainder()`。

### 4.10.3 数值算法

- `std::iota()`。
- `std::accumulate()`。
- `std::inner_product()`。
- `std::partial_sum()`。
- `std::adjacent_difference()`。

---

## 4.11 其他标准库扩展（Other Standard Library Extensions）

### 4.11.1 输入输出扩展（I/O Extensions）

- `std::to_string()`。
- `std::stoi()`。
- `std::stol()`。
- `std::stoll()`。
- `std::stoul()`。
- `std::stoull()`。
- `std::stof()`。
- `std::stod()`。
- `std::stold()`。
- `std::getline()` 的相关扩展用法。

### 4.11.2 字符串与字符处理

- `std::u16string`。
- `std::u32string`。
- `std::u16string_view`：C++17。
- `std::u32string_view`：C++17。
- `std::to_string()`。
- Unicode 字符串基础支持。

### 4.11.3 文件系统与路径

- C++11：标准库尚未提供现代 `std::filesystem`。
- C++17：引入 `std::filesystem`。
- 路径处理与文件系统操作的标准化。

### 4.11.4 其他实用工具

- `std::chrono` 与并发库的集成。
- `std::move` 与标准容器的集成。
- `std::initializer_list` 与容器初始化。
- `std::hash`。
- `std::swap`。
- `std::begin()`。
- `std::end()`。
- `std::cbegin()`。
- `std::cend()`。
- `std::exchange()`：C++14。

---

## 4.12 C++11 标准库组件之间的关系（Relationships Between Library Components）

### 4.12.1 Callable 体系

- Function Pointer。
- Function Object。
- Lambda。
- `std::function`。
- `std::bind`。
- `std::reference_wrapper`。
- `std::invoke`：C++17。

### 4.12.2 异步任务体系

- `std::thread`。
- `std::async`。
- `std::future`。
- `std::shared_future`。
- `std::promise`。
- `std::packaged_task`。

### 4.12.3 资源管理体系

- RAII。
- `std::unique_ptr`。
- `std::shared_ptr`。
- `std::weak_ptr`。
- Custom Deleter。
- Resource Ownership。

### 4.12.4 并发同步体系

- `std::mutex`。
- `std::lock_guard`。
- `std::unique_lock`。
- `std::condition_variable`。
- `std::atomic`。
- Memory Ordering。

### 4.12.5 类型与泛型编程体系

- `std::tuple`。
- Type Traits。
- `std::ratio`。
- `std::result_of`。
- Variadic Templates。
- Perfect Forwarding。

---

## 4.13 C++11 标准库总结（C++11 Standard Library Summary）

### 4.13.1 核心组件分类

| 功能领域 | 代表组件 |
|---|---|
| 智能指针 | `unique_ptr`、`shared_ptr`、`weak_ptr` |
| 函数式工具 | `function`、`bind`、`ref`、`cref` |
| 异步任务 | `future`、`promise`、`async`、`packaged_task` |
| 并发编程 | `thread`、`mutex`、`condition_variable`、`atomic` |
| 容器 | `array`、`forward_list`、`unordered_map`、`unordered_set` |
| 元组 | `tuple`、`tie`、`make_tuple` |
| 类型工具 | `type_traits`、`ratio`、`declval` |
| 时间库 | `chrono` |
| 随机数 | `random` |
| 正则表达式 | `regex` |
| 数值计算 | `complex`、`valarray`、`numeric_limits` |

### 4.13.2 主要头文件索引

| 头文件 | 主要组件 |
|---|---|
| `<memory>` | 智能指针、`allocator` |
| `<functional>` | `function`、`bind`、`ref` |
| `<future>` | `future`、`promise`、`async` |
| `<thread>` | `thread`、`this_thread` |
| `<mutex>` | Mutex、Lock Wrappers |
| `<condition_variable>` | Condition Variable |
| `<atomic>` | Atomic Operations |
| `<array>` | `std::array` |
| `<forward_list>` | `std::forward_list` |
| `<unordered_map>` | `unordered_map` |
| `<unordered_set>` | `unordered_set` |
| `<tuple>` | Tuple |
| `<type_traits>` | Type Traits |
| `<ratio>` | Compile-time Rational Arithmetic |
| `<chrono>` | Time Utilities |
| `<random>` | Random Number Library |
| `<regex>` | Regular Expressions |
| `<complex>` | Complex Numbers |
| `<valarray>` | Numeric Arrays |
| `<limits>` | Numeric Limits |
| `<initializer_list>` | Initializer List |
| `<utility>` | `move`、`forward`、`pair`、`declval` |

### 4.13.3 C++11 标准库的历史意义

C++11 标准库使 C++ 从传统的系统编程语言进一步发展为具备现代资源管理、泛型编程、函数式编程、异步任务和标准化并发能力的通用编程语言。

它为现代 C++ 软件工程建立了重要基础，也为 C++14、C++17、C++20 及后续标准的发展提供了核心组件。

---

## 导航

⬅️ 上一节：[3 C++11 新增核心语言特性](3_c++11_new_concepts/3.00_介绍.md)

⏺️ 当前节：[4 C++11 标准库新增特性](4_c++11_std_new_concepts.md)

➡️ 下一节：[5 C++17 New Concepts](5_c++17_new_concepts.md)

⬆️ 返回上级：[my note](0_大纲.md)

↕️ 教材名称：[my note](0_大纲.md)

🆗 本教材采用中英双语编写，Markdown 格式。
