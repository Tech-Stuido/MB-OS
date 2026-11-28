#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sudo apt update
sudo apt install -y python3 python3-venv python3-pyside6.qtwidgets python3-pyside6.qtgui python3-pyside6.qtcore
python3 -m venv --system-site-packages .venv
echo "MB OS dependencies installed. Start with ./run.sh"
