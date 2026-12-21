#!/opt/homebrew/opt/bash/bin/bash


for fruit in apple banana pear; do
    echo "Current Fruit: "  $fruit
done

for (( i=1; i < 5; i++)); do
    echo "Current Order : " $i
done

arr=(a b c d e)
for item in ${arr[@]}; do
    echo "Item:" $item
done


i=0
while [[ $i -lt  5 ]]; do
    echo "i:" $i
    ((i=i+1))
done

i=0

until [[ $i == 10 ]]; do
    echo "until i : " $i
    ((i++))
done

i=0
select fruit in apple banana cherry; do
    echo "You chose: $fruit" $i
    if (($i == 2)); then
        break
    fi
    ((i++))
done

while read line; do
    echo "Line: " $line
done < "note.txt"

cat "note.txt" | while read line; do
    echo "cat line : " $line
done

for line in $(cat "note.txt"); do
    echo "For Line: " $line
done
