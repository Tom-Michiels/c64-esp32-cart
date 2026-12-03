"""Check the board file itself (run with KiCad's Python):
  - every pad carries the net that netlist.py gives that pin
  - pin 1 and the direction of pin numbering are right on both sides
    (a chip on the bottom must be mirrored when seen from the top)
  - the edge connector: contact 1 on the left of the top side with the
    fingers towards the viewer, A under 1, 2.54 mm pitch
  - the dev board sockets: pin 1 of both rows at the end near the C64,
    J1 on the right, rows 25.40 mm apart (netlist DEVKIT_ROW)
  - the SRAM footprints fit the package drawings in pins/notes.md
  - every chip has its 100 nF capacitor close to its supply pin: on the same
    side within 6 mm, or on the other side directly under the pin (2 mm);
    and, once the board is routed, joined to that pin by at most 12 mm of
    copper (a capacitor right under a pin is no use if the track between
    them goes round by another chip)
"""
import heapq
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
sys.path.insert(0, src)
import netlist as N  # noqa: E402

board = pcbnew.LoadBoard(os.path.join(src, "cart.kicad_pcb"))
mm = pcbnew.ToMM
problems = []
fps = {f.GetReference(): f for f in board.GetFootprints()}
parts = {p["ref"]: p for p in N.PARTS}

# board coordinates -> the netlist's (x right, y up from the finger edge)
edge = board.GetBoardEdgesBoundingBox()
X0, YB = mm(edge.GetLeft()), mm(edge.GetBottom())


def xy(pad):
    p = pad.GetPosition()
    return mm(p.x) - X0, YB - mm(p.y)


# 1. nets
checked = 0
for ref, p in parts.items():
    if ref not in fps:
        problems.append("%s is not on the board" % ref)
        continue
    for pad in fps[ref].Pads():
        num = pad.GetNumber()
        key = num
        if ref == "A1":                       # footprint pads are J1_n / J3_n
            key = num
        want = p["pins"].get(key)
        got = pad.GetNetname()
        if want is None:
            if got and not got.startswith("unconnected"):
                problems.append("%s pad %s carries %s but the netlist leaves it open" % (ref, num, got))
        elif got != want:
            problems.append("%s pad %s carries %s, netlist says %s" % (ref, num, got or "nothing", want))
        checked += 1

# 2. numbering direction of the SO packages
for ref, f in fps.items():
    if not ref.startswith("U"):
        continue
    pads = {int(p.GetNumber()): xy(p) for p in f.Pads()}
    n = len(pads)
    cx = sum(v[0] for v in pads.values()) / n
    cy = sum(v[1] for v in pads.values()) / n
    area = 0.0
    for i in range(1, n + 1):
        a, b = pads[i], pads[i % n + 1]
        area += (a[0] - cx) * (b[1] - cy) - (b[0] - cx) * (a[1] - cy)
    ccw = area > 0                              # seen from the top
    bottom = f.GetLayer() == pcbnew.B_Cu
    if ccw == bottom:
        problems.append("%s: pins run %s seen from the top, wrong for a part on the %s side"
                        % (ref, "counter-clockwise" if ccw else "clockwise", "bottom" if bottom else "top"))
    side = "B" if bottom else "F"
    if parts[ref]["side"] != side:
        problems.append("%s is on side %s, netlist says %s" % (ref, side, parts[ref]["side"]))

# 3. edge connector
cn = {p.GetNumber(): p for p in fps["CN1"].Pads()}
top = [str(i) for i in range(1, 23)]
bot = list("ABCDEFHJKLMNPRSTUVWXYZ")
for i, (t, b) in enumerate(zip(top, bot)):
    tx, ty = xy(cn[t]); bx, by = xy(cn[b])
    if not cn[t].IsOnLayer(pcbnew.F_Cu) or cn[t].IsOnLayer(pcbnew.B_Cu):
        problems.append("edge contact %s is not on the top side only" % t)
    if not cn[b].IsOnLayer(pcbnew.B_Cu) or cn[b].IsOnLayer(pcbnew.F_Cu):
        problems.append("edge contact %s is not on the bottom side only" % b)
    if abs(tx - bx) > 0.01:
        problems.append("edge contact %s is not under %s" % (b, t))
    if i and abs(tx - xy(cn[top[i - 1]])[0] - 2.54) > 0.01:
        problems.append("edge pitch between %s and %s is not 2.54 mm" % (top[i - 1], t))
x1, x22 = xy(cn["1"])[0], xy(cn["22"])[0]
if not x1 < x22:
    problems.append("edge contact 1 is not on the left (fingers towards the viewer, top side up)")
centre = (x1 + x22) / 2
width = mm(edge.GetWidth())
if abs(centre - width / 2) > 0.05:
    problems.append("edge fingers are not centred on the board (%.2f vs %.2f)" % (centre, width / 2))
finger_y = max(xy(p)[1] + mm(p.GetSize().y) / 2 for p in cn.values())

# 4. dev board sockets
a1 = {}
for p in fps["A1"].Pads():
    a1.setdefault(p.GetNumber(), []).append(xy(p))
j1 = [a1["J1_%d" % i][0] for i in range(1, 23)]
if not all(abs(j1[i][0] - j1[0][0]) < 0.01 and abs(j1[i][1] - j1[0][1] - 2.54 * i) < 0.01 for i in range(22)):
    problems.append("dev board J1 row is not a straight 2.54 mm row running away from the C64")
rows = sorted({round(x, 2) for x, y in a1["J3_1"]})
gaps = sorted(round(j1[0][0] - x, 2) for x in rows)
if gaps != [N.DEVKIT_ROW]:
    problems.append("dev board row spacing is %s, expected %.2f" % (gaps, N.DEVKIT_ROW))
for x, y in a1["J3_1"]:
    if abs(y - j1[0][1]) > 0.01:
        problems.append("dev board J3 pin 1 is not level with J1 pin 1")
if not all(x < j1[0][0] for x in rows):
    problems.append("dev board J3 is not to the left of J1 (USB end away from the C64)")

# 5. SRAM footprints against the package drawings (pins/notes.md)
for ref, lo, hi, body in (("U17", 14.097 - 0.305, 14.097 + 0.305, 11.303), ("U19", 11.811 - 0.305, 11.811 + 0.305, 8.636)):
    f = fps[ref]
    pads = list(f.Pads())
    ang = f.GetOrientationDegrees() % 180
    across = [mm(p.GetPosition().y if abs(ang - 90) > 1 and False else 0) for p in pads]
    # measure across the two rows in the footprint's own frame
    pts = [(mm(p.GetFPRelativePosition().x), mm(p.GetFPRelativePosition().y), mm(p.GetSize().x), mm(p.GetSize().y)) for p in pads]
    xs = [abs(q[0]) for q in pts]
    half = sum(xs) / len(xs)
    padlen = pts[0][2]
    outer, inner = 2 * (half + padlen / 2), 2 * (half - padlen / 2)
    foot_inner = lo - 2 * 1.1                    # where the flat of the lead begins, generously
    if outer < hi:
        problems.append("%s footprint: pads end at %.2f mm across, the leads can reach %.2f" % (ref, outer, hi))
    if inner > foot_inner + 1.0:
        problems.append("%s footprint: pads start at %.2f mm across, lead feet may start at %.2f" % (ref, inner, foot_inner))
    if inner < body - 0.6:
        problems.append("%s footprint: pads reach %.2f mm under a %.2f mm body" % (ref, (body - inner) / 2, body))
    print("  %s pads cover %.2f to %.2f mm across; leads span %.2f to %.2f, body %.2f" % (ref, inner, outer, lo, hi, body))

# 6. decoupling: distance from each chip's supply pin to its capacitor
def seg_dist(a, b, c, d):
    """Smallest distance between segments a-b and c-d."""
    def pt(p, q, r):
        vx, vy = r[0] - q[0], r[1] - q[1]
        L = vx * vx + vy * vy
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - q[0]) * vx + (p[1] - q[1]) * vy) / L))
        return math.hypot(p[0] - q[0] - t * vx, p[1] - q[1] - t * vy)
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0:
        return 0.0
    return min(pt(a, c, d), pt(b, c, d), pt(c, a, b), pt(d, a, b))


_copper = {}


def copper(net):
    """The tracks, vias and pads of one net as a graph: (items, neighbours). Tracks are cut
    into pieces of at most 1 mm so that a branch half-way along one is measured from there."""
    if net in _copper:
        return _copper[net]
    items = []
    for t in board.GetTracks():
        if t.GetNetname() != net:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            q = (mm(t.GetPosition().x), mm(t.GetPosition().y))
            items.append(dict(a=q, b=q, r=mm(t.GetWidth(pcbnew.F_Cu)) / 2, layers=None, len=0.0, pad=None))
        else:
            a = (mm(t.GetStart().x), mm(t.GetStart().y)); b = (mm(t.GetEnd().x), mm(t.GetEnd().y))
            n = max(1, int(math.ceil(math.dist(a, b))))
            for i in range(n):
                q1 = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
                q2 = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
                items.append(dict(a=q1, b=q2, r=mm(t.GetWidth()) / 2, layers={t.GetLayer()}, len=math.dist(q1, q2), pad=None))
    for f in board.GetFootprints():
        for pad in f.Pads():
            if pad.GetNetname() != net:
                continue
            bb = pad.GetBoundingBox()
            c = (mm(bb.GetCenter().x), mm(bb.GetCenter().y))
            hx, hy = mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2
            r = min(hx, hy)                         # a pad as a thick line along its long side
            a, b = ((c[0] - hx + r, c[1]), (c[0] + hx - r, c[1])) if hx >= hy else ((c[0], c[1] - hy + r), (c[0], c[1] + hy - r))
            layers = None if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else {pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu}
            items.append(dict(a=a, b=b, r=r, layers=layers, len=0.0, pad=pad))
    near = [[] for _ in items]
    for i, u in enumerate(items):
        for j in range(i + 1, len(items)):
            v = items[j]
            if u["layers"] is not None and v["layers"] is not None and not (u["layers"] & v["layers"]):
                continue
            if abs(u["a"][0] - v["a"][0]) > 6 or abs(u["a"][1] - v["a"][1]) > 6:
                continue
            if seg_dist(u["a"], u["b"], v["a"], v["b"]) <= u["r"] + v["r"] + 0.001:
                near[i].append(j); near[j].append(i)
    _copper[net] = (items, near)
    return _copper[net]


def copper_path(net, pad_a, pad_b):
    """Millimetres of track between two pads of one net; None if tracks do not join them."""
    items, near = copper(net)
    src = next(i for i, u in enumerate(items) if u["pad"] is not None and u["pad"].GetPosition() == pad_a.GetPosition()
               and u["pad"].GetParentFootprint().GetReference() == pad_a.GetParentFootprint().GetReference())
    dst = next(i for i, u in enumerate(items) if u["pad"] is not None and u["pad"].GetPosition() == pad_b.GetPosition()
               and u["pad"].GetParentFootprint().GetReference() == pad_b.GetParentFootprint().GetReference())
    dist = {src: 0.0}
    heap = [(0.0, src)]
    while heap:
        d0, i = heapq.heappop(heap)
        if i == dst:
            return d0
        if d0 > dist.get(i, 1e9):
            continue
        for j in near[i]:
            d1 = d0 + items[j]["len"]
            if d1 < dist.get(j, 1e9):
                dist[j] = d1
                heapq.heappush(heap, (d1, j))
    return None


routed = any(t.Type() == pcbnew.PCB_TRACE_T and not t.IsLocked() for t in board.GetTracks())
worst = 0
worst_path = (0.0, "")
other_side = []
for p in N.PARTS:
    if "decouples" not in p:
        continue
    chip = parts[p["decouples"]]
    rail = p["pins"]["1"]
    vcc = [pad for pad in fps[chip["ref"]].Pads() if pad.GetNetname() == rail]
    cap = [pad for pad in fps[p["ref"]].Pads() if pad.GetNetname() == rail]
    through_hole = all(pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for pad in vcc)   # socket pins reach both sides
    d = min(math.dist(xy(a), xy(b)) for a in vcc for b in cap)
    if fps[p["ref"]].GetLayer() != fps[chip["ref"]].GetLayer() and not through_hole:
        other_side.append(p["ref"])             # on the other side: must sit right under the supply pin
        if d > 2.0:
            problems.append("%s is on the other side from %s and %.1f mm from its supply pin" % (p["ref"], chip["ref"], d))
    worst = max(worst, d)
    if d > 6.0:
        problems.append("%s is %.1f mm from the supply pin of %s" % (p["ref"], d, chip["ref"]))
    if routed:
        paths = [copper_path(rail, a, b) for a in vcc for b in cap]
        paths = [q for q in paths if q is not None]
        if not paths:
            problems.append("%s is not joined to the supply pin of %s by tracks" % (p["ref"], chip["ref"]))
        else:
            worst_path = max(worst_path, (min(paths), p["ref"]))
            if min(paths) > 12.0:
                problems.append("%s reaches the supply pin of %s through %.1f mm of track" % (p["ref"], chip["ref"], min(paths)))

print("board audit: %d pads compared with the netlist; fingers reach %.1f mm; farthest decoupling capacitor %.1f mm from its supply pin"
      % (checked, finger_y, worst))
if routed:
    print("  longest track between a capacitor and its chip's supply pin: %.1f mm (%s)" % worst_path)
for pr in problems:
    print("  PROBLEM " + pr)
if other_side:
    print("  on the other side, under the supply pin: " + " ".join(other_side))
print("%d problems" % len(problems))
sys.exit(1 if problems else 0)
