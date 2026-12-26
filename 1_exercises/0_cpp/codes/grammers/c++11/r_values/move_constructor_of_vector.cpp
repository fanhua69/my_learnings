// uuid: fe5d0d72-d8da-4dfb-bf6d-1f307005c410

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Item {
        public:
        int value;

        explicit Item(int v) : value(v) {
            cout << "Constructor : " << value << '\n';
        }
        Item(const Item &other) : value(other.value)
        {
            cout << "Copy Constructor " << value << '\n';
        }

        Item (Item &&other) noexcept  : value(other.value)
        {
            other.value = -1;
            cout << "Move constructor : " << value << '\n';
        }
    };

} // === compiling unit namespace end

void move_constructor_of_vector_main()
{
    std::vector<Item> items;
    Item a(100);
    items.push_back(a);
    cout << "1:" << a.value << '\n';

    Item b(200);
    items.push_back(std::move(b));
    cout << "2:" << b.value << '\n';

    items.emplace_back(300);
    // emplace_back` 是原位构造（In-place Construction），不是移动构造的同义词。
}

// [5.1.4.16.5 std vector 中的移动语义](@tb:29b1eb4d-3ab2-46e3-9e89-9c70b9426981:95)