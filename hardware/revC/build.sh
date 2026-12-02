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
NAME=c64-esp32-cart-revC
mkdir -p out

place() { "$KPY" gen_board.py; }

route() {
    "$KPY" route.py export
    rm -f out/cart.ses
    # The router's optimisation pass sometimes never finishes: give it four
    # minutes, then fall back to routing without it.
    perl -e 'alarm 240; exec @ARGV' java -jar "$JAR" -de out/cart.dsn -do out/cart.ses \
        -mp "${PASSES:-300}" -oit 3 > out/freerouting.log 2>&1 || true
    if [ ! -s out/cart.ses ]; then
        echo "optimised routing did not finish; routing without optimisation"
        java -jar "$JAR" -de out/cart.dsn -do out/cart.ses -mp "${PASSES:-300}" -mt 0 > out/freerouting.log 2>&1
    fi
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
    ls out/gerbers
    echo "Gerbers: out/$NAME-gerbers.zip"
}

case "${1:-all}" in
    place) place ;;
    route) route ;;
    export) export_all ;;
    all) place; route; export_all ;;
    *) echo "usage: build.sh [place|route|export|all]"; exit 1 ;;
esac
