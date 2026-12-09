#!/bin/bash -p
set -eu
exec /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    /usr/bin/python3 -B -E -s -- "${BASH_SOURCE[0]%/*}/bootstrap_host.py" "$@"
