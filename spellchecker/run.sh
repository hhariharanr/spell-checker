#!/usr/bin/env bash
# One-step set-up and start for the virtual lab.
set -e
cd "$(dirname "$0")"
[ -d venv ] || python3 -m venv venv
. venv/Scripts/activate
pip install -q -r requirements.txt
python app.py "$@"
