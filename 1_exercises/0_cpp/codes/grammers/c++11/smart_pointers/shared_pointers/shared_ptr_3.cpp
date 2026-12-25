// uuid: 961182ca-182d-4f0d-8245-6c19e79624ab

//
//  shared_ptr_3.cpp
//  testcpp3
//
//  Created by hua fan on 2024-11-09.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class Animal
{
    public:
        virtual void bark()
        {
            cout << "Barking Animal" << endl;
        }
};

class Dog : public Animal
{
public:
    string name_;

    Dog(string name)
    {
        cout << "Created:" << name << endl;
        name_=name;
    }

    Dog()
    {
        cout << "Nameless created" << endl;
    }

    Dog(Dog && o)
    {
        cout << "Created by rvalue:" << o.name_ << endl;
        this->name_ = std::move(o.name_);
    }

    ~Dog()
    {
        cout << "Deleted:" << name_ << endl;
    }

    void bark()
    {
        cout << "dog:" << name_ << "rules" << endl;
    }
};

void foo3()
{
    Dog d;
    cout << d.name_ << endl;
}

} // === compiling unit namespace end

void shared_ptr_3_main()
{
    foo3();
}

