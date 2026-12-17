#!/bin/bash
set -eu
cd -- "$(dirname -- "$(readlink -f -- "$0")")"
if [[ $EUID == 0 ]]; then echo "Run as the desktop user. Only apt uses sudo."; exit 1; fi
sudo apt-get update
sudo apt-get install -y python3-venv python3-tk python3-sympy rpicam-apps
python3 -m venv --system-site-packages venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python -m py_compile main.py handheld.py configure_ai.py desktop_start.py
venv/bin/python -c 'import tkinter, serial, sympy; from openai import OpenAI'
echo "Installed. Run ./configure_ai.py for online modes and ./start_calculator.sh to launch."
