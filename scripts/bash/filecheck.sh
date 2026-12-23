#!/bin/bash

if [ -z "$1" ]; then
    echo "Usage: ./filecheck.sh <filename>"
    exit 1
fi

if [ -f "$1" ]; then
	size=$(stat -c %s "$1")
	echo "$1 Size: $size bytes"
else
	echo "File not found: $1"
fi
