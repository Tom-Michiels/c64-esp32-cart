"""Build cart.kicad_pcb (placed and pre-wired, not yet routed) and
cart.kicad_pro from netlist.py.

Run with KiCad's own Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 gen_board.py
"""
import json
import math
import os
import sys

import pcbnew
from pcbnew import FromMM, VECTOR2I

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import netlist as N  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD_FP = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OWN_FP = os.path.join(HERE, N.LIB + ".pretty")
X0, Y0 = 100.0, 40.0                     # where the board sits on the KiCad sheet
mm = pcbnew.ToMM


def P(x, y):
    """Board coordinates (y up from the finger edge) -> KiCad sheet position."""
    return VECTOR2I(FromMM(X0 + x), FromMM(Y0 + N.BOARD_H - y))


def board_xy(pos):
    """KiCad sheet position -> board coordinates."""
    return mm(pos.x) - X0, N.BOARD_H - (mm(pos.y) - Y0)


# ------------------------------------------------------------ own footprints
def write_footprints():
    os.makedirs(OWN_FP, exist_ok=True)

    # C64 expansion port fingers. Origin: bottom-left corner of the board.
    # Dimensions follow the long-proven OpenC64Cart footprint (58.42 mm wide,
    # 1.524 mm fingers at 2.54 mm pitch, first finger 2.54 mm from the corner).
    # The fingers stop 0.2 mm short of the edge; the bevel removes that anyway.
    top = [str(i) for i in range(1, 23)]
    bottom = list("ABCDEFHJKLMNPRSTUVWXYZ")
    pads = []
    for i in range(22):
        x = 2.54 * (i + 1)
        pads.append('  (pad "%s" smd rect (at %.3f -4.05) (size 1.524 7.7) (layers "F.Cu" "F.Mask"))' % (top[i], x))
        pads.append('  (pad "%s" smd rect (at %.3f -4.05) (size 1.524 7.7) (layers "B.Cu" "B.Mask"))' % (bottom[i], x))
    with open(os.path.join(OWN_FP, "C64_EDGE_44.kicad_mod"), "w") as f:
        f.write('(footprint "C64_EDGE_44" (version 20211014) (generator c64cart) (layer "F.Cu")\n'
                '  (attr exclude_from_pos_files exclude_from_bom)\n'
                '  (fp_text reference "REF**" (at 29.21 -9.6) (layer "F.SilkS") hide (effects (font (size 1 1) (thickness 0.15))))\n'
                '  (fp_text value "C64_EDGE_44" (at 29.21 -11) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
                '  (fp_text user "1" (at 2.54 -9.0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
                '  (fp_text user "22" (at 55.88 -9.0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
                '  (fp_text user "A" (at 2.54 -9.0) (layer "B.SilkS") (effects (font (size 1 1) (thickness 0.15)) (justify mirror)))\n'
                '  (fp_text user "Z" (at 55.88 -9.0) (layer "B.SilkS") (effects (font (size 1 1) (thickness 0.15)) (justify mirror)))\n'
                + "\n".join(pads) + "\n)\n")

    # ESP32-S3-DevKitC-1 on pin sockets. Origin: J1 pin 1 (3V3, antenna end).
    # J1 runs along +x. J3 sits beside it; three rows so that boards with
    # 22.86, 25.40 and 27.94 mm row spacing all fit. Same-numbered pads of
    # the three rows are the same pin.
    pads = []
    for i in range(22):
        x = 2.54 * i
        shape = "rect" if i == 0 else "circle"
        pads.append('  (pad "J1_%d" thru_hole %s (at %.2f 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (i + 1, shape, x))
        for row in (22.86, 25.40, 27.94):
            pads.append('  (pad "J3_%d" thru_hole circle (at %.2f %.2f) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (i + 1, x, -row))
    silk = []

    def line(x1, y1, x2, y2):
        silk.append('  (fp_line (start %.2f %.2f) (end %.2f %.2f) (layer "F.SilkS") (width 0.12))' % (x1, y1, x2, y2))
    for yy in (1.4, -1.4):                              # J1 row box
        line(-1.4, yy, 54.74, yy)
    line(-1.4, -1.4, -1.4, 1.4); line(54.74, -1.4, 54.74, 1.4)
    line(-1.4, -21.4, 54.74, -21.4); line(-1.4, -29.4, 54.74, -29.4)   # J3 rows box
    line(-1.4, -21.4, -1.4, -29.4); line(54.74, -21.4, 54.74, -29.4)
    with open(os.path.join(OWN_FP, "ESP32_S3_DEVKITC_MULTI.kicad_mod"), "w") as f:
        f.write('(footprint "ESP32_S3_DEVKITC_MULTI" (version 20211014) (generator c64cart) (layer "F.Cu")\n'
                '  (attr through_hole)\n'
                '  (fp_text reference "REF**" (at 26.67 -11.4) (layer "F.SilkS") hide (effects (font (size 1.2 1.2) (thickness 0.18))))\n'
                '  (fp_text value "ESP32_S3_DEVKITC_MULTI" (at 26.67 -8) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
                '  (fp_text user "< antenna   ESP32-S3-DevKitC-1 goes here   USB >" (at 26.67 -2.6) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.13))))\n'
                '  (fp_text user "3V3" (at -2.6 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
                '  (fp_text user "5V G" (at 56.4 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
                '  (fp_text user "J3: use the row that fits your board" (at 26.67 -20.2) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.13))))\n'
                + "\n".join(silk) + "\n" + "\n".join(pads) + "\n)\n")


# -------------------------------------------------------------------- helpers
def text(board, s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(size * 0.15))
    if rot:
        t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)


def put_footprint(board, fp, pos, rot, side):
    fp.SetPosition(P(*pos))
    board.Add(fp)                               # KiCad crashes if a part is flipped before it is on a board
    if side == "B":
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)


def label(fp, p):
    """Silkscreen labels that help hand assembly and do not pile up."""
    ref, val = fp.Reference(), fp.Value()
    x, y = p["pos"]
    name = p["ref"]
    back = p["side"] == "B"

    def put(txt, dx, dy, size, angle=0):
        txt.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS)
        txt.SetVisible(True)
        txt.SetPosition(P(x + dx, y + dy))
        txt.SetTextAngleDegrees(angle)
        txt.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
        txt.SetTextThickness(FromMM(size * 0.15))
        txt.SetMirrored(back)

    if name.startswith("U"):                    # chip: name and type inside the body outline
        big = p["fp"] != N.SO14
        upright = p["rot"] % 180 == 0           # long axis runs up the board
        off, size = (1.2, 1.0) if big else (0.8, 0.75)
        if upright:
            sign = 1 if back else -1
            put(ref, sign * off, 0, size, 90)
            put(val, -sign * off, 0, size, 90)
        else:
            put(ref, 0, off, size)
            put(val, 0, -off, size)
    elif name in ("A1", "J4", "J5", "JP1", "CN1") or p["value"] in ("100n", "220R"):
        ref.SetVisible(False)                   # labelled as a group instead
    elif name.startswith("RN"):                 # upright along a board edge
        put(ref, 1.9, 5.0, 0.8, 90)
        put(val, 1.9, 13.5, 0.8, 90)
    elif name.startswith("SW"):
        put(ref, -6.6, 0, 0.9, 90)
    elif name in ("C11", "R9", "R13"):
        put(ref, 0, 1.9, 0.8)
    elif name in ("C12", "R12"):
        put(ref, 0, -1.9, 0.8)
    elif name in ("R11", "C14"):
        put(ref, -1.9, 0, 0.7, 90)
    elif name == "C13":
        ref.SetVisible(False)
    elif name == "D1":
        put(ref, 0, -2.6, 0.8)
    elif name in ("R10", "D2"):
        put(ref, 0, 1.9, 0.8)


def place_decoupling(board, fps, netinfo):
    """One 100 nF capacitor at the end of each chip, beside its supply pin."""
    for p in N.PARTS:
        if "decouples" not in p:
            continue
        chip = next(q for q in N.PARTS if q["ref"] == p["decouples"])
        cfp = fps[chip["ref"]]
        cx, cy = board_xy(cfp.GetPosition())
        pts = [board_xy(pad.GetPosition()) for pad in cfp.Pads()]
        vpad = next(pad for pad in cfp.Pads() if pad.GetNumber() == str(N.PINS[chip["fp"]]))
        vx, vy = board_xy(vpad.GetPosition())
        ext_x = max(q[0] for q in pts) - min(q[0] for q in pts)
        ext_y = max(q[1] for q in pts) - min(q[1] for q in pts)
        if ext_x >= ext_y:                      # pin rows run along x
            end = math.copysign(ext_x / 2 + 0.6 + 1.75, vx - cx)
            pos = (cx + end, cy + (vy - cy) * 0.5)
            rot = 90
            want = (0, math.copysign(1, vy - cy))
        else:
            end = math.copysign(ext_y / 2 + 0.6 + 1.75, vy - cy)
            pos = (cx + (vx - cx) * 0.5, cy + end)
            rot = 0
            want = (math.copysign(1, vx - cx), 0)
        fp = pcbnew.FootprintLoad(os.path.join(KICAD_FP, p["fp"][0] + ".pretty"), p["fp"][1])
        fp.SetReference(p["ref"]); fp.SetValue(p["value"]); fp.SetFPID(pcbnew.LIB_ID(*p["fp"]))
        put_footprint(board, fp, pos, rot, chip["side"])
        # pad 1 (the supply rail) goes on the side of the chip's supply pin row
        pad1 = next(pad for pad in fp.Pads() if pad.GetNumber() == "1")
        px, py = board_xy(pad1.GetPosition())
        if (px - pos[0]) * want[0] + (py - pos[1]) * want[1] < 0:
            fp.SetOrientationDegrees(rot + 180)
        p["pos"], p["rot"], p["side"] = pos, rot, chip["side"]
        fp.Reference().SetVisible(False)
        for pad in fp.Pads():
            pad.SetNet(netinfo[p["pins"][pad.GetNumber()]])
        fps[p["ref"]] = fp


def prewire(board, netinfo):
    """Wiring done here rather than by the autorouter, which treats ground as
    "the plane will take care of it" and leaves same-numbered pads unlinked:
      - every surface-mount ground pad gets a short track to a via into the
        ground plane
      - the ground fingers get a via just above the finger area
      - the three alternative J3 socket rows are linked pin by pin, and so
        are the two pads of each push-button contact
    All of it is locked so the router leaves it alone."""
    gnd = netinfo["GND"]
    W, H, R = N.BOARD_W, N.BOARD_H, N.CORNER_R

    pads = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            c = bb.GetCenter()
            npth = pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
            grow = 1.7 if npth else 0.0         # room for a screw head around mounting holes
            layers = set()
            if npth or pad.IsOnLayer(pcbnew.F_Cu):
                layers.add(pcbnew.F_Cu)
            if npth or pad.IsOnLayer(pcbnew.B_Cu):
                layers.add(pcbnew.B_Cu)
            pads.append(dict(x=mm(c.x), y=mm(c.y), hx=mm(bb.GetWidth()) / 2 + grow, hy=mm(bb.GetHeight()) / 2 + grow,
                             net=pad.GetNetname(), pad=pad, fp=fp, layers=layers))
    vias = []                                   # (x, y) of ground vias placed so far

    def gap(px, py, r, p):
        dx = max(abs(px - p["x"]) - p["hx"], 0.0)
        dy = max(abs(py - p["y"]) - p["hy"], 0.0)
        return math.hypot(dx, dy) - r

    def on_board(px, py):
        xb, yu = px - X0, Y0 + H - py           # back to board coordinates
        if yu < 9.6 or yu > H - 0.9 or xb < 0.9 or xb > W - 0.9:
            return False
        if yu > H - R:                          # rounded corners
            for cx in (R, W - R):
                if (cx == R and xb < R) or (cx != R and xb > W - R):
                    if math.hypot(xb - cx, yu - (H - R)) > R - 0.9:
                        return False
        return True

    def clear(px, py, r, own, need, layer=None):
        for p in pads:
            if p is own or (layer is not None and layer not in p["layers"]):
                continue
            if gap(px, py, r, p) < (0.12 if p["net"] == "GND" else need):
                return False
        return True

    def track(layer, x1, y1, x2, y2, net, width=0.4):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(VECTOR2I(FromMM(x1), FromMM(y1)))
        t.SetEnd(VECTOR2I(FromMM(x2), FromMM(y2)))
        t.SetWidth(FromMM(width))
        t.SetLayer(layer)
        t.SetNet(net)
        t.SetLocked(True)
        board.Add(t)

    def via(px, py):
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(VECTOR2I(FromMM(px), FromMM(py)))
        v.SetWidth(pcbnew.F_Cu, FromMM(0.8))
        v.SetDrill(FromMM(0.4))
        v.SetNet(gnd)
        v.SetLocked(True)
        board.Add(v)
        vias.append((px, py))

    def path_clear(x1, y1, x2, y2, own, layer):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.15))
        return all(clear(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, 0.2, own, 0.2, layer) for i in range(n + 1))

    def pad_layer(p):
        return pcbnew.B_Cu if p["pad"].IsOnLayer(pcbnew.B_Cu) and not p["pad"].IsOnLayer(pcbnew.F_Cu) else pcbnew.F_Cu

    # --- same-numbered pads that belong together: J3 rows, button contacts
    links = 0
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref != "A1" and not ref.startswith("SW"):
            continue
        groups = {}
        for pad in fp.Pads():
            if pad.GetNetname() and pad.GetNetname() != "GND" and (ref != "A1" or pad.GetNumber().startswith("J3_")):
                groups.setdefault(pad.GetNumber(), []).append(pad)
        for num, group in groups.items():
            group.sort(key=lambda q: (q.GetPosition().x, q.GetPosition().y))
            for q1, q2 in zip(group, group[1:]):
                a, b = q1.GetPosition(), q2.GetPosition()
                track(pcbnew.F_Cu, mm(a.x), mm(a.y), mm(b.x), mm(b.y), q1.GetNet())
                links += 1
                n = max(2, int(math.hypot(mm(b.x - a.x), mm(b.y - a.y)) / 0.3))
                for i in range(n + 1):          # the link is an obstacle for the ground vias below
                    pads.append(dict(x=mm(a.x) + mm(b.x - a.x) * i / n, y=mm(a.y) + mm(b.y - a.y) * i / n,
                                     hx=0.2, hy=0.2, net=q1.GetNetname(), pad=None, fp=fp,
                                     layers={pcbnew.F_Cu, pcbnew.B_Cu}))
    # --- ground fingers
    for p in pads:
        if p["pad"] is not None and p["fp"].GetReference() == "CN1" and p["net"] == "GND":
            vx, vy = p["x"], Y0 + H - 10.4
            if not any(abs(vx - a) < 0.1 and abs(vy - b) < 0.1 for a, b in vias):
                via(vx, vy)
            track(pad_layer(p), p["x"], p["y"], vx, vy, gnd)

    # --- surface-mount ground pads
    failed = []
    count = 0
    for p in pads:
        pad = p["pad"]
        if pad is None or p["net"] != "GND" or pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or p["fp"].GetReference() == "CN1":
            continue
        layer = pad_layer(p)
        fc = p["fp"].GetPosition()
        if p["hx"] >= p["hy"]:                  # pad lies along x: leave along x
            ux, uy = (1.0 if p["x"] >= mm(fc.x) else -1.0), 0.0
            reach = p["hx"]
        else:
            ux, uy = 0.0, (1.0 if p["y"] >= mm(fc.y) else -1.0)
            reach = p["hy"]
        done = False
        for vx, vy in vias:                     # an existing ground via close by will do
            if math.hypot(vx - p["x"], vy - p["y"]) < 2.7 and path_clear(p["x"], p["y"], vx, vy, p, layer):
                track(layer, p["x"], p["y"], vx, vy, gnd)
                done = True
                break
        if not done:
            cands = []
            for d in (reach + 0.75, reach + 1.2, reach + 1.8):
                cands.append((p["x"] + ux * d, p["y"] + uy * d))            # outwards
            for d in (reach + 0.75, reach + 1.3, reach + 2.0):
                cands.append((p["x"] - ux * d, p["y"] - uy * d))            # inwards, under the part
            for side in (1.0, -1.0):                                        # diagonally outwards
                cands.append((p["x"] + ux * (reach + 0.9) + uy * side * 0.9, p["y"] + uy * (reach + 0.9) + ux * side * 0.9))
            for d in (1.3, 1.8, 2.4):                                       # sideways, then anywhere near
                for side in (1.0, -1.0):
                    cands.append((p["x"] + uy * side * d, p["y"] + ux * side * d))
            for ang in range(0, 360, 30):
                for d in (1.6, 2.2, 2.8, 3.4):
                    cands.append((p["x"] + d * math.cos(math.radians(ang)), p["y"] + d * math.sin(math.radians(ang))))
            for vx, vy in cands:
                if not on_board(vx, vy) or not clear(vx, vy, 0.4, p, 0.25):
                    continue
                if any(math.hypot(vx - a, vy - b) < 1.0 for a, b in vias):
                    continue
                if not path_clear(p["x"], p["y"], vx, vy, p, layer):
                    continue
                via(vx, vy)
                track(layer, p["x"], p["y"], vx, vy, gnd)
                done = True
                break
        if done:
            count += 1
        else:
            failed.append("%s.%s" % (p["fp"].GetReference(), pad.GetNumber()))
    if failed:
        print("NO ROOM for a ground via at: " + " ".join(failed))
        if not os.environ.get("ALLOW_UNWIRED"):
            raise SystemExit(1)

    # ground pins of the J3 rows are through-hole: the plane joins them
    print("prewired: %d ground pads to %d plane vias, %d pad links" % (count, len(vias), links))


# -------------------------------------------------------------------- board
def build():
    write_footprints()
    board = pcbnew.BOARD()
    # Four layers: top signals, solid ground plane, inner signals, bottom signals.
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)

    netinfo = {}
    for name in sorted(N.nets()):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni

    fps = {}
    for p in N.PARTS:
        if "decouples" in p:
            continue
        lib, name = p["fp"]
        libdir = OWN_FP if lib == N.LIB else os.path.join(KICAD_FP, lib + ".pretty")
        fp = pcbnew.FootprintLoad(libdir, name)
        if fp is None:
            raise SystemExit("footprint not found: %s:%s" % (lib, name))
        fp.SetReference(p["ref"])
        fp.SetValue(p["value"])
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        put_footprint(board, fp, p["pos"], p["rot"], p["side"])
        label(fp, p)
        seen = set()
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num in p["pins"]:
                pad.SetNet(netinfo[p["pins"][num]])
                seen.add(num)
        missing = set(p["pins"]) - seen
        if missing:
            raise SystemExit("%s: footprint has no pad(s) %s" % (p["ref"], sorted(missing)))
        fps[p["ref"]] = fp
    place_decoupling(board, fps, netinfo)

    # Mounting holes: plain 3.2 mm holes for M3 screws, no copper.
    for i, (hx, hy) in enumerate(N.HOLES):
        fp = pcbnew.FootprintLoad(os.path.join(KICAD_FP, "MountingHole.pretty"), "MountingHole_3.2mm_M3")
        fp.SetReference("H%d" % (i + 1))
        fp.SetValue("M3")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3"))
        fp.SetPosition(P(hx, hy))
        fp.Reference().SetVisible(False)
        board.Add(fp)

    # Outline: a plain rectangle with rounded corners at the far end.
    W, H, r = N.BOARD_W, N.BOARD_H, N.CORNER_R

    def edge(a, b):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1))
        board.Add(s)

    def corner(a, cx, cy, b):
        k = r * math.sqrt(0.5)
        midpt = (cx + math.copysign(k, (a[0] + b[0]) / 2 - cx), cy + k)
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*a), P(*midpt), P(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1))
        board.Add(s)

    edge((0, 0), (W, 0))
    edge((W, 0), (W, H - r))
    corner((W, H - r), W - r, H - r, (W - r, H))
    edge((W - r, H), (r, H))
    corner((r, H), r, H - r, (0, H - r))
    edge((0, H - r), (0, 0))

    F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
    text(board, "C64 ESP32 CART rev %s" % N.REV, 9.5, 25.3, 0.8)
    text(board, "this side up - into the C64", 31.0, 9.4, 0.9)
    text(board, "small caps by the chips: 100n", 44.4, 27.0, 0.65)
    text(board, "SD: G V MISO MOSI SCK CS", 44.9, 93.5, 0.7)
    text(board, "3V3 SD 5V", 57.2, 90.0, 0.65, F, 90)
    text(board, "PWR", 40.0, 96.3, 0.8)
    text(board, "DEBUG", 4.8, 76.5, 0.7, F, 90)
    text(board, "buttons", 55.9, 60.5, 0.8, F, 90)
    text(board, "%s rev %s - untested prototype" % (N.NAME, N.REV), W / 2, 97.6, 1.0, B)
    text(board, "R1-R8 220R", 46.5, 37.1, 0.7, B)
    text(board, "small caps by the chips: 100n", 23.6, 67.0, 0.65, B)

    # Ground plane on the first inner layer. It stops short of the fingers:
    # the bevel on that edge cuts into the inner layers.
    z = pcbnew.ZONE(board)
    z.SetLayer(pcbnew.In1_Cu)
    z.SetNet(netinfo["GND"])
    z.SetZoneName("GND plane")
    z.Outline().NewOutline()
    for x, y in N.inner_polygon(0.5, 9.0):
        z.Outline().Append(P(x, y))
    z.SetLocalClearance(FromMM(0.25))
    z.SetMinThickness(FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(FromMM(0.3))
    z.SetThermalReliefSpokeWidth(FromMM(0.4))
    board.Add(z)

    prewire(board, netinfo)

    # Nothing but the fingers in the finger area: no vias, no inner tracks.
    for layers, tracks, vias in (((pcbnew.In1_Cu, pcbnew.In2_Cu), True, True),
                                 ((pcbnew.F_Cu, pcbnew.B_Cu), False, True)):
        k = pcbnew.ZONE(board)
        k.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        for layer in layers:
            ls.AddLayer(layer)
        k.SetLayerSet(ls)
        k.SetDoNotAllowTracks(tracks)
        k.SetDoNotAllowVias(vias)
        k.SetDoNotAllowCopperPour(True)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        k.Outline().NewOutline()
        for x, y in ((0.0, 0.0), (W, 0.0), (W, 8.6), (0.0, 8.6)):
            k.Outline().Append(P(x, y))
        board.Add(k)

    out = os.path.join(HERE, "cart.kicad_pcb")
    pcbnew.SaveBoard(out, board)

    # Project file: net classes and manufacturing limits (well inside JLCPCB's).
    default = dict(name="Default", clearance=0.17, track_width=0.2, via_diameter=0.7, via_drill=0.3,
                   microvia_diameter=0.3, microvia_drill=0.1, diff_pair_gap=0.25, diff_pair_width=0.2,
                   diff_pair_via_gap=0.25, bus_width=12, wire_width=6, line_style=0, priority=2147483647,
                   pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)")
    power = dict(default, name="Power", track_width=0.4, via_diameter=0.8, via_drill=0.4, priority=0)
    pro = {
        "board": {"design_settings": {
            "rules": {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.5,
                      "min_via_annular_width": 0.13, "min_through_hole_diameter": 0.3,
                      "min_copper_edge_clearance": 0.0,     # enforced by cart.kicad_dru instead
                      "min_hole_to_hole": 0.5,
                      "min_hole_clearance": 0.25, "min_silk_clearance": 0.0,
                      "min_text_height": 0.6, "min_text_thickness": 0.08,
                      "min_resolved_spokes": 1},
            "track_widths": [0.0, 0.2, 0.4],
            "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.7, "drill": 0.3}],
            "rule_severities": {"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore",
                                "silk_overlap": "ignore", "silk_over_copper": "ignore",
                                "silk_edge_clearance": "ignore", "text_height": "ignore",
                                "text_thickness": "ignore"},
        }},
        "net_settings": {"classes": [default, power],
                         "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in N.POWER_NETS],
                         "meta": {"version": 4}},
        "meta": {"filename": "cart.kicad_pro", "version": 3},
    }
    with open(os.path.join(HERE, "cart.kicad_pro"), "w") as f:
        json.dump(pro, f, indent=2)

    # Copper stays 0.4 mm from the board edge, except the card-edge fingers,
    # which must reach it.
    with open(os.path.join(HERE, "cart.kicad_dru"), "w") as f:
        f.write('(version 1)\n'
                '(rule "copper to board edge"\n'
                '  (condition "!A.memberOfFootprint(\'CN1\') && !B.memberOfFootprint(\'CN1\')")\n'
                '  (constraint edge_clearance (min 0.4mm)))\n')
    return out


if __name__ == "__main__":
    path = build()
    b = pcbnew.LoadBoard(path)
    print("wrote", path, "-", len(list(b.GetFootprints())), "footprints,", b.GetNetCount(), "nets")
    for ref, pads in (("U1", ("1", "2", "9", "12", "19", "20")), ("U2", ("2", "9", "12", "19")),
                      ("U3", ("12", "19")), ("U13", ("2", "9", "20")), ("U17", ("1", "16", "32")),
                      ("A1", ("J1_1", "J1_22", "J3_1"))):
        fp = b.FindFootprintByReference(ref)
        out = []
        for pad in fp.Pads():
            if pad.GetNumber() in pads:
                x, y = board_xy(pad.GetPosition())
                out.append("%s(%s)=%.1f,%.1f" % (pad.GetNumber(), pad.GetNetname(), x, y))
        print(" ", ref, " ".join(out))
