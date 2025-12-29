#!/bin/bash
SCRIPT_DIR="$(dirname "$(realpath $0)")"


cd $SCRIPT_DIR
echo $SCRIPT_DIR
. "$SCRIPT_DIR/venv/bin/activate"
python3 ./back.py
