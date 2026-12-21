#!/bin/bash

count=0
echo "helloworld" | while read line; do
    echo "Line read:" $line
    count=$((count+1))
done
echo "Count as last:" "${count}"