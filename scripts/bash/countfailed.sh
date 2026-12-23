#!/bin/bash

if [ -z "$1" ]; then
	echo 'Usage: ./countfailed.sh <logfile>'
	exit 1
fi

if [ -f "$1" ]; then
	N=$(grep -c FAILED "$1")
	echo "Failed logins: $N"
else
	echo "File not found: $1"
	exit 1
fi 

