#!/bin/bash

x=0
while [[ -n "$x" ]]
do
    echo "Enter some text (return to quit)"
    read x
    if [[ -n "$x" ]]; then
        echo "You said:" $x
    fi
done
