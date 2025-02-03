#!/bin/bash

set -e

script_dir=$(dirname $0)
pushd $script_dir/.. > /dev/null

if [[ "$1" == "--help" || "$1" == "-h" ]]; then
    echo "Usage: $0 [--skip-build] [-s]"
    echo "  --skip-build/-s: Skip building and just check progress"
    exit 0
fi

if [[ "$1" != "--skip-build" || "$1" == "-s" ]]; then
    ./tools/build.sh -s
fi

python3 -m mapfile_parser progress out/SLUS_218.99.map asm asm/nonmatchings/

popd > /dev/null
