#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p results build
g++ -std=c++17 -O3 -Wall -Wextra -pedantic src/verify.cpp -o build/verify
./build/verify "${1:-1000000}" results
python3 src/audit.py results
