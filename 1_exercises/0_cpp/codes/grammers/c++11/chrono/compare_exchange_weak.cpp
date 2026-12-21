// uuid: c88ed1eb-249b-4a93-9fbc-45df3bc00131

//
//  compare_exchange_weak.cpp
//  testcpp3
//
//  Created by hua fan on 2024-01-01.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
class lock_free_stack
{
private:
    struct node
    {
        T data;
        node *next;

        node(T const &data_) : data(data_)
        {
        }
    };

    std::atomic<node*> head;

public:
    void push(T const &data)
    {
        node *const new_node = new node(data);
        new_node->next = head.load();
        while(!head.compare_exchange_weak(new_node->next, new_node))
        {};
    }
};

} // === compiling unit namespace end

void compare_exchange_weak_main()
{
}
