#!/opt/homebrew/opt/bash/bin/bash

echo -n "Enter your age:"
read age

case "$age" in
    1)
        echo -n "Li " "$age";;
    2) 
        echo -n "zh " "$age";;
    *)
        echo -n "dont know";;
esac



