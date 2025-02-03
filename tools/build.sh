#!/bin/bash

# Get directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"

# CD into project dir
cd $DIR/..

# Ensure disc/SLUS_218.99 exists
if [ ! -f disc/SLUS_218.99 ]; then
  echo "Error: SLUS_218.99 not found. Copy it from your own game disc to the 'disc' directory of this project."
  exit
fi


# Configure and build
if [[ "$1" == "--skip-build" || "$1" == "-s" ]]; then
    python3 configure.py -c -s
else
	python3 configure.py -c
fi
ninja
