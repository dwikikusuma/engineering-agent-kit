#!/bin/bash -p
set -eu
exec /usr/bin/python3 -B -E -s -- "${BASH_SOURCE[0]%/*}/verify_environment.py" "$@"
