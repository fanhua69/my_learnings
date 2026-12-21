

read file

while IFS= read line; do
    echo "line : " $line
done < $file