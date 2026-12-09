#!/bin/bash -p
set -eu
if (( EUID == 0 )); then
    printf '%s\n' 'User bootstrap must run as a non-root user.' >&2
    exit 1
fi
exec /usr/bin/python3 -B -E -s -- "${BASH_SOURCE[0]%/*}/bootstrap_user.py" "$@"
