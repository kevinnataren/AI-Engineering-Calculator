#!/bin/bash
set -eu
cd -- "$(dirname -- "$(readlink -f -- "$0")")"
# Existing installs may have exported the key in the interactive shell.
if [[ -z ${OPENAI_API_KEY:-} && ! -s "$HOME/.config/ai-calculator/OPENAI_API_KEY" && -f "$HOME/.bashrc" ]]; then
    exec /bin/bash -ic 'cd -- "$1" && exec ./venv/bin/python main.py' calculator "$PWD"
fi
exec ./venv/bin/python main.py
