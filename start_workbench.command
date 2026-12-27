#!/bin/bash
cd "$(dirname "$0")"
if [ -x .venv/bin/python ]; then
  .venv/bin/python -X utf8 app.py --no-browser
else
  python3 -X utf8 app.py --no-browser
fi
