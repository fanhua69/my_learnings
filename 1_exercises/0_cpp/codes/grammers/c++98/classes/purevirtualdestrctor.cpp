// uuid: 67fd3991-9d29-4672-9c6e-f4a5fd049f31

//
//  purevirtualdestrctor.cpp
//  testcpp2
//
//  Created by hua fan on 2023-09-03.
//

#include "headers.h"

namespace // === compiling unit namespace start
{

class purevirtualDestructor
{
public:
virtual ~purevirtualDestructor()=0;
};

purevirtualDestructor::~purevirtualDestructor()
{}

class ff: public purevirtualDestructor
{
public:
~ff(){}

};

ff f;

} // === compiling unit namespace end

void purevirtualdestrctor_main()
{
}
