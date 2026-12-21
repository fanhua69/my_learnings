#!/bin/zsh

text="abc123"

if [[ "$text" =~ '\S+' ]]; then
      echo "Matched with \\S+"
  else
        echo "No match with \\S+"
fi

if [[ "$text" =~ '[^[:space:]]+' ]]; then
      echo "Matched with [^[:space:]]+"
  else
        echo "No match with [^[:space:]]+"
fi
