#!/opt/homebrew/opt/bash/bin/bash


my_list=(1 2 3 4 5)
my_list+=(6 7 8)

echo "${my_list[0]}"

for item in "${my_list[@]}"; do
    echo "$item"
done

my_list=("hellow world"  "david fan"  "smith wang")
for item in "${!my_list[@]}"; do
    echo "item:" "${item}"
done


