#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ -x "../nx2android/.venv/bin/python" ]; then
    exec "../nx2android/.venv/bin/python" "./porter_gui.py" "$@"
elif [ -x "./work/nx2android/.venv/bin/python" ]; then
    exec "./work/nx2android/.venv/bin/python" "./porter_gui.py" "$@"
else
    exec python3 "./porter_gui.py" "$@"
fi
