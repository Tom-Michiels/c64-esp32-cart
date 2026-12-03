#!/bin/sh
# Regenerate everything in hardware/ from netlist.py.
#   ./build.sh place    place parts only (cart.kicad_pcb, unrouted)
#   ./build.sh route    autoroute and add ground pours (several minutes)
#   ./build.sh export   design rule check, Gerbers, renders, docs
#   ./build.sh all      all three
set -e
cd "$(dirname "$0")"
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
JAR=tools/freerouting-1.9.0.jar          # 2.1.0 wrote incomplete session files for this board
NAME=c64-esp32-cart-revD
mkdir -p out

place() { "$KPY" gen_board.py; }

route() {
    "$KPY" route.py export
    rm -f out/cart.ses
    # Without the router's optimisation pass, which sometimes never finishes.
    java -jar "$JAR" -de out/cart.dsn -do out/cart.ses -mp "${PASSES:-120}" -mt 0 > out/freerouting.log 2>&1
    "$KPY" route.py import
}

export_all() {
    "$KC" pcb drc --format json --severity-all -o out/drc.json cart.kicad_pcb > /dev/null
    python3 check_drc.py out/drc.json
    rm -rf out/gerbers && mkdir -p out/gerbers
    "$KC" pcb export gerbers -o out/gerbers/ \
        --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
        --subtract-soldermask cart.kicad_pcb > /dev/null
    "$KC" pcb export drill -o out/gerbers/ --format excellon --drill-origin absolute \
        --excellon-units mm --excellon-zeros-format decimal cart.kicad_pcb > /dev/null
    rm -f out/gerbers/*.gbrjob                       # fabs only want the layers and the drill file
    rm -f out/$NAME-gerbers.zip
    (cd out/gerbers && zip -q ../$NAME-gerbers.zip *)
    "$KC" pcb render --side top --width 900 --height 1500 --background opaque -o out/board_top.png cart.kicad_pcb > /dev/null
    "$KC" pcb render --side bottom --width 900 --height 1500 --background opaque -o out/board_bottom.png cart.kicad_pcb > /dev/null
    python3 gen_docs.py
    # where every part goes, both sides (needs matplotlib; skipped without it)
    "$KPY" gen_placement.py dump > /dev/null 2>&1 && python3 gen_placement.py draw > /dev/null 2>&1 \
        || echo "(no matplotlib: out/placement_*.png and out/placement.pdf not refreshed)"
    # both sides in one picture (needs Pillow; skipped without it), and the order folder
    python3 -c "
from PIL import Image
a, b = Image.open('out/board_top.png'), Image.open('out/board_bottom.png')
im = Image.new('RGB', (a.width + b.width + 20, a.height), 'white'); im.paste(a, (0, 0)); im.paste(b, (a.width + 20, 0))
im.save('out/board_both_sides.png')" 2>/dev/null || echo "(no Pillow: out/board_both_sides.png not refreshed)"
    # the four copper layers side by side (needs rsvg-convert and Pillow; skipped without them)
    T=$(mktemp -d)
    for L in F.Cu In1.Cu In2.Cu B.Cu; do
        "$KC" pcb export svg --layers $L,Edge.Cuts --black-and-white --page-size-mode 2 --exclude-drawing-sheet \
            -o "$T/$L.svg" cart.kicad_pcb > /dev/null 2>&1
        rsvg-convert -h 1100 -b white "$T/$L.svg" -o "$T/$L.png" 2>/dev/null
    done
    python3 -c "
import sys
from PIL import Image
ims = [Image.open(sys.argv[1] + '/' + n + '.png').convert('RGB') for n in ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')]
cell = 705
out = Image.new('RGB', (cell * 4, 1100), 'white')
for k, i in enumerate(ims):
    out.paste(i, (k * cell + (cell - i.width) // 2, 0))
out.save('out/copper_layers.png')" "$T" 2>/dev/null || echo "(no rsvg-convert or Pillow: out/copper_layers.png not refreshed)"
    rm -rf "$T"
    mkdir -p ../order/jlcpcb
    cp out/$NAME-gerbers.zip out/board_both_sides.png ../order/jlcpcb/
    ls out/gerbers
    echo "Gerbers: out/$NAME-gerbers.zip, copied to ../order/jlcpcb/"
}

case "${1:-all}" in
    place) place ;;
    route) route ;;
    export) export_all ;;
    all) place; route; export_all ;;
    *) echo "usage: build.sh [place|route|export|all]"; exit 1 ;;
esac
