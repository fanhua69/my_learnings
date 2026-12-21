#!/bin/bash

while echo -n "please enter something:" ; read f
do
    case $f in
        world | hello) echo "Hello english";;
        howdy) echo "American";;
        bye) break;;
        *) echo "Please type hello, howdy, bye";;
    esac
done
