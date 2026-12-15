#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
./verify.sh
if grep -q '^- \[ \]' ../docs/VALIDATION.md || ! grep -q '^Release signed: .\+' ../docs/VALIDATION.md; then
    echo "Hold. Physical checks or release signature pending in docs/VALIDATION.md."
    exit 1
fi
dest=$(mktemp -d "$PWD/out/review.XXXXXX")
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --output "$dest/" Keystone.kicad_pcb
kicad-cli pcb export drill --format excellon --output "$dest/" Keystone.kicad_pcb
(cd "$dest" && zip -q ../"$(basename "$dest")".zip ./*)
echo "Inspect $dest.zip before ordering."
