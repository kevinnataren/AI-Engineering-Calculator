#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
for script in *.sh pcb/*.sh; do bash -n "$script"; done
python3 -m py_compile main.py handheld.py configure_ai.py desktop_start.py check_pi.py
python3 -m unittest discover -s tests -v
binary=$(mktemp)
trap 'rm -f "$binary"' EXIT
for flag in -DLEGACY -DREV_A; do
    g++ -std=c++17 -Wall -Wextra -Werror "$flag" tests/keys.cpp -o "$binary"
    "$binary"
    echo "Passed matrix test $flag"
done
