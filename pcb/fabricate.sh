#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
./verify.sh
record=../docs/VALIDATION.md
if [[ ! -s "$record" ]] || grep -qE '^ *- \[ \]' "$record" ||
   [[ $(grep -cE '^- \[x\]' "$record") -lt 8 ]] ||
   ! grep -qE '^Release signed: [[:alnum:]]+' "$record"; then
    echo "Hold. Physical checks or release signature pending in docs/VALIDATION.md."
    exit 1
fi
dest=$(mktemp -d "$PWD/out/review.XXXXXX")
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --output "$dest/" Keystone.kicad_pcb
kicad-cli pcb export drill --format excellon --output "$dest/" Keystone.kicad_pcb
(cd "$dest" && zip -q ../"$(basename "$dest")".zip ./*)
echo "Inspect $dest.zip before ordering."
