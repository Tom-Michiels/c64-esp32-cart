"""Summarise a kicad-cli DRC report (JSON). Exit status 1 if anything is left."""
import collections
import json
import sys

d = json.load(open(sys.argv[1]))
viol = d.get("violations", [])
unconnected = d.get("unconnected_items", [])
by_type = collections.Counter((v["severity"], v["type"]) for v in viol)
print("DRC: %d violations, %d unconnected items" % (len(viol), len(unconnected)))
for (sev, typ), n in sorted(by_type.items()):
    print("  %-8s %-28s %d" % (sev, typ, n))
for v in viol[:12]:
    print("   -", v["type"], "|", " / ".join(i["description"] for i in v["items"])[:140])
for u in unconnected[:12]:
    print("   - unconnected |", " / ".join(i["description"] for i in u["items"])[:140])
sys.exit(1 if viol or unconnected else 0)
