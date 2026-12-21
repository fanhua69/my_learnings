#!/opt/homebrew/opt/bash/bin/bash

read -p  "please enter your name:" user

echo "Caprilized: "  "${user^^}"
echo "Lowercased: "  "${user,,}"
