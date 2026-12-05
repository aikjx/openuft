#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 src/verify.py "$@"
python3 src/audit_preprint.py
python3 src/test_verify.py
