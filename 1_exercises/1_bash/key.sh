read -rsn1 key1
read -rsn1 key2
read -rsn1 key3
echo "You pressed: $key1$key2$key3" | od -c
