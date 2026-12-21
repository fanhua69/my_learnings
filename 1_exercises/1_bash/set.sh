#!/opt/homebrew/opt/bash/bin/bash

declare -A myset;
myset[1]=1
myset[2]=2
myset[2]=3
myset[4]=4

for i in "${!myset[@]}"; do
    echo "$i" "${myset[$i]}"
done

echo "${myset[*]}"


if [ -n "${myset[6]}" ]; then
    echo "4 is in the set"
else
    echo "6 is not in the set"
fi


