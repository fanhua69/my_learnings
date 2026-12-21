#!/opt/homebrew/opt/bash/bin/bash


if [[ "$1" == "" ]]; then
    echo "Give me a file name"
    exit 1
fi

n=0
while IFS= read -r line; do
    ((n=n+1))
    if((n==10)); then
        break
    fi

    echo "Line :" $line

done < $1




