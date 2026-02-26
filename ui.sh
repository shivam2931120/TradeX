#!/usr/bin/env bash
# yeh script trading bot ka tkinter GUI launch karta hai

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$SCRIPT_DIR/venv/bin/python3"
UI="$SCRIPT_DIR/ui_tk.py"

if [[ ! -f "$PYTHON" ]]; then
    echo "[✗] venv/bin/python3 nahi mila. Run:"
    echo "    python3 -m venv venv && venv/bin/pip install -r requirements.txt"
    exit 1
fi

if [[ ! -f "$UI" ]]; then
    echo "[✗] ui_tk.py nahi mila at $UI"
    exit 1
fi

exec "$PYTHON" "$UI"