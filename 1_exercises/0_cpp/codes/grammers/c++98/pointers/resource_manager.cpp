// uuid: b15ed14f-f8a1-4e57-9096-ab71a3bffd76

//
//  resourceManager.cpp
//  testcpp3
//
//  Created by hua fan on 2024-11-10.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class Person
{
public:
    Person(string name): pName_ (new string(name))
    {}

    ~Person()
    {
        cout << "Person deleted:" << pName_ << endl;
        delete pName_;
    }

    void printName()
    {
        cout << pName_ <<endl;
    }

    string* pName_;

};

} // === compiling unit namespace end

void resource_manager_main()
{
    vector<Person> persons;
    persons.push_back(Person("George"));
    persons.front().printName();
    cout <<  " bye " << endl;
}

