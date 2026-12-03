#!/bin/sh
# Product pictures into renders/:  ./render.sh [draft|final] [hero rear top side detail board board_top board_bottom]
# Exports the board (KiCad) and the case (SolidCraft) as scene files, then renders with Blender Cycles.
set -e
cd "$(dirname "$0")"
SC=../../solidcraft/target/release/solidcraft-cli
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p build/blender
python3 gen_case.py > /dev/null
[ build/blender/board.glb -nt ../hardware/cart.kicad_pcb ] || "$KC" pcb export glb --include-tracks --include-pads --include-zones \
    --include-silkscreen --include-soldermask --subst-models --no-dnp -f -o build/blender/board.glb ../hardware/cart.kicad_pcb > /dev/null 2>&1
[ build/blender/case.glb -nt gen_case.py ] || "$SC" run build/assembly.json --out build/blender/case.glb --quality finest --quiet
"$BLENDER" -b -P blender_scene.py -- "$@" > build/blender/log.txt 2>&1
grep -E "RENDERED|Error|Traceback" build/blender/log.txt
