#!/opt/homebrew/opt/bash/bin/bash

echo -n "Please enter a file name: " 

echo $MY_VAR

read -r file

read l w c < <(wc < "$file")

printf "Line : %d  Words: %d Characters: %d \n" $l $w $c


n=0
while IFS= read -r line
do
    echo "Line: $line"
    (( n=n+1 ))
done < $file

echo "Total Lines: " $n
