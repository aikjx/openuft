#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
export PYTHONPATH=src
python3 scripts/run_all.py
