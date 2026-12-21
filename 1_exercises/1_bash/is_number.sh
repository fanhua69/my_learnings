#!/opt/homebrew/opt/bash/bin/bash

is_number ()
{
    [[ "$1" =~ ^[0-9]+$ ]]
    echo "frim the function hello world"
    return 1
}

h=$(is_number 12)
echo "function result echo:" "$h"

is_number 9

x=$?

echo $x

if [[ $? -eq 0 ]]; then
    y=true
else
    y=false
fi


echo $y

