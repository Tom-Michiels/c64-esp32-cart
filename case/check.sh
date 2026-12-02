#!/bin/sh
# Build one part and print what SolidCraft measured: ./check.sh top|bottom|button
SC="$(dirname "$0")/../../solidcraft/target/release/solidcraft-cli"
cd "$(dirname "$0")"
for p in "$@"; do
  echo "== $p"; rm -f build/$p.eval.json
  "$SC" eval build/$p.json --json-out build/$p.eval.json >/dev/null 2>build/$p.err; tail -3 build/$p.err | cut -c1-500
  python3 - build/$p.eval.json <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception as e:
    print("no result"); sys.exit()
for b in d.get("bodies", []):
    print(b["name"], "vol %.0f mm3" % b["volume_mm3"], "bbox", [round(v, 2) for v in b["bbox"]["min"]], [round(v, 2) for v in b["bbox"]["max"]], "faces", b["faces"], "closed", b["closed"])
for t in d.get("timeline", []):
    if t["error"] or t["warning"]: print("  ", t["name"], "ERR" if t["error"] else "warn", (t["error"] or t["warning"])[:300])
PY
done
