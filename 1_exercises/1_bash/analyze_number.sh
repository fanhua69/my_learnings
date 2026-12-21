#!/opt/homebrew/opt/bash/bin/bash

function is_integer
{
    [[ "$1" =~ ^-?[0-9]+$ ]]
}

function is_float
{
    [[ "$1" =~ ^-?[0-9]*\.[0-9]+$ ]]
}

echo -n "Please enter a number:"
read -r n
echo "you entered: " $n

if is_integer $n; then
    if (($n > 0)); then
        echo "Positive"
    elif (($n == 0)); then
        echo "Zero"
    else
        echo "negtive"
    fi
elif is_float $n; then
    echo "Is float"
    printf "%.2f\n" $n
else
    echo "don't know"
fi


