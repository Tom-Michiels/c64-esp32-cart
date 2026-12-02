#!/bin/sh
# Build the case: part scripts, fit check, print files. Pictures: python3 render.py final
#   ./build.sh         everything except the pictures
set -e
cd "$(dirname "$0")"
SC=../../solidcraft/target/release/solidcraft-cli
BOARD=../hardware/cart.kicad_pcb
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli

# the board with its parts, to check the fit against
[ board.step -nt "$BOARD" ] || "$KC" pcb export step --subst-models --no-dnp -f -o board.step "$BOARD" > /dev/null 2>&1

python3 gen_case.py
mkdir -p print
for p in top bottom button; do
    "$SC" run build/$p.json --out print/case_$p.step --out print/case_$p.stl --quality fine --quiet
done
./check.sh top bottom button

# shells, caps, dev board and the real board together: nothing may overlap
"$SC" run build/assembly_check.json --results --json-out build/assembly_check.results.json > /dev/null
python3 - <<'PY'
import json
r = json.load(open("build/assembly_check.results.json"))
r = r["results"] if isinstance(r, dict) else r
i, c = r[-2], r[-1]
print("fit check: %d overlaps, %d pairs left unchecked" % (i["count"], len(i.get("unchecked", []))))
for x in i.get("interferences", []):
    print("  OVERLAP %s | %s  %.2f mm3" % (x["a"], x["b"], x.get("volume_mm3", 0)))
for x in c.get("near", []):
    print("  closer than 0.3 mm: %s - %s (%.2f mm)" % (x["a"], x["b"], x["distance_mm"]))
PY
ls -la print
