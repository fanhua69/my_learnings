// uuid: 20e2fd95-59a0-4387-8d6b-a9ffa09be60e

//
//  ring_buffer.cpp
//  testcpp3
//
//  Created by hua fan on 2025-10-24.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

template <typename T>
class RingBuffer
{
public:
    RingBuffer(int n) : m_capacity (n), m_vector(n), m_head(0), m_tail(0)
    {
    }

    void pushdata(T d)
    {
        if(m_tail - m_head >= m_capacity)
            return;

        int p = m_tail % m_capacity;
        m_vector[p] = d;
        m_tail++;
    }

    std::optional<T> popdata()
    {
        if(m_tail == m_head)
            return {};

        int p = m_head % m_capacity;
        T d = m_vector[p];
        m_head++;
        return d;
    }

protected:

    int m_head;
    int m_tail;
    vector<T> m_vector;
    int m_capacity;
};

} // === compiling unit namespace end

void ring_buffer_main()
{
}
