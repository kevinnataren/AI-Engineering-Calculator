#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
mkdir -p out
kicad-cli sch erc --exit-code-violations -o out/erc.txt Keystone.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations -o out/drc.txt Keystone.kicad_pcb
python3 tools/audit.py
