// uuid: 457d7f8a-a00d-4ba7-831b-699f316bc52d

//
//  destructor.cpp
//  testcpp3
//
//  Created by hua fan on 2024-11-14.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class dog
{
    public:
        virtual ~dog()
        {
            cout << "dog destructed" << endl;
        }
};

class yellowdog : public dog
{
    public:
        virtual ~yellowdog()
        {
            cout << "yellow dog destructed" << endl;
        }
};

class dogfactory
{
public:
    static unique_ptr<dog> createYellowDog()
    {
        return make_unique<yellowdog>();
    }
};

} // === compiling unit namespace end

void destructor_main()
{
    unique_ptr<dog> p = dogfactory::createYellowDog();
}
