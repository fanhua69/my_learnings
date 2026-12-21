#!/opt/homebrew/opt/bash/bin/bash

if [ -z "$1" ]; then
    echo "Please provide a name"
    exit 1
fi

# 全部大写
echo ${1^^}  

# ${1,,} 全部小写
if [ "${1,,}" = david ]  || [ "${1^^}" = HUA ]; then
    echo "Oh, you are the boss here"
elif [ ${1,,} = help ]; then
    echo " I don't know you,you are not the boss here"
fi


