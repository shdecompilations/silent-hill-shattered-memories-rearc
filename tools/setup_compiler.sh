#!/bin/bash

set -e

echo "Installation of game's compiler and assembler"

TOP=$(cd "$(dirname "$0")"; pwd)/..

die() { # perl-style `die` expressions.
	echo "Error: $@"
	exit 1
}

download() {
	echo "Downloading $1..."
	wget -qP /tmp $1
}

# Download game compiler.

echo "Installating game compiler"

download "https://github.com/AngheloAlf/SN-Systems-ProDG_for_PS2_3.01/releases/latest/download/eegcc_2.95.3_sn_v1.36.tar.gz"

echo "Extracting compiler to $TOP/tools..."
cd $TOP/tools
mkdir -p ee-gcc2.95.3-136
cd ee-gcc2.95.3-136
tar -xzf /tmp/eegcc_2.95.3_sn_v1.36.tar.gz

rm -f /tmp/eegcc_2.95.3_sn_v1.36.tar.gz


# Download game assembler.

echo "Installating game assembler"

download "https://github.com/AngheloAlf/SN-Systems-ProDG_for_PS2_2.0/releases/latest/download/eegcc_sn_v2.73a.tar.gz"

echo "Extracting assembler to $TOP/tools..."
cd $TOP/tools
mkdir -p ee-gcc2.95.2-273a
cd ee-gcc2.95.2-273a
tar -xzf /tmp/eegcc_sn_v2.73a.tar.gz

rm -f /tmp/eegcc_sn_v2.73a.tar.gz

echo "Setup complete!"
