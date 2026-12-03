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

    # ESP32-S3-DevKitC-1 clone on pin sockets, to the dimensions in netlist.py
    # (DEVKIT_*). Origin: J1 pin 1 (3V3, antenna end). J1 runs along +x, J3
    # beside it at -y.
    row, wid, end, ant = N.DEVKIT_ROW, N.DEVKIT_W, N.DEVKIT_END, N.DEVKIT_ANT
    pads = []
    for i in range(22):
        x = 2.54 * i
        shape = "rect" if i == 0 else "circle"
        pads.append('  (pad "J1_%d" thru_hole %s (at %.2f 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (i + 1, shape, x))
        pads.append('  (pad "J3_%d" thru_hole circle (at %.2f %.2f) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))' % (i + 1, x, -row))
    silk = []

    def line(x1, y1, x2, y2, layer="F.SilkS"):
        silk.append('  (fp_line (start %.2f %.2f) (end %.2f %.2f) (layer "%s") (width 0.12))' % (x1, y1, x2, y2, layer))
    for y0 in (0.0, -row):                              # a box around each socket row
        for yy in (y0 + 1.4, y0 - 1.4):
            line(-1.4, yy, 54.74, yy)
        line(-1.4, y0 - 1.4, -1.4, y0 + 1.4); line(54.74, y0 - 1.4, 54.74, y0 + 1.4)
    x0, x1 = -end, 53.34 + end                          # the two ends of the dev board's own PCB
    ym, yp = -row / 2 - wid / 2, -row / 2 + wid / 2
    line(x0, -1.9, x0, -row + 1.9)                      # the far end is where RN1's outline starts
    for a, b, c, d in ((x0, ym, x1, ym), (x1, ym, x1, yp), (x1, yp, x0, yp), (x0, yp, x0, ym),      # PCB outline
                       (x0, -row / 2 - 9.0, x0 - ant, -row / 2 - 9.0), (x0 - ant, -row / 2 - 9.0, x0 - ant, -row / 2 + 9.0),
                       (x0 - ant, -row / 2 + 9.0, x0, -row / 2 + 9.0)):                             # module overhang (18 mm wide)
        line(a, b, c, d, "F.Fab")
    name = next(p for p in N.PARTS if p["ref"] == "A1")["fp"][1]
    with open(os.path.join(OWN_FP, name + ".kicad_mod"), "w") as f:
        f.write('(footprint "%s" (version 20211014) (generator c64cart) (layer "F.Cu")\n' % name +
                '  (attr through_hole)\n'
                '  (fp_text reference "REF**" (at 26.67 -11.4) (layer "F.SilkS") hide (effects (font (size 1.2 1.2) (thickness 0.18))))\n'
                '  (fp_text value "%s" (at 26.67 -8) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n' % name +
                '  (fp_text user "< antenna   ESP32-S3-DevKitC-1 goes here   USB >" (at 26.67 -11.5) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.13))))\n'
                '  (fp_text user "3V3" (at -2.6 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
                '  (fp_text user "5V G" (at 52.07 -2.7) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
                '  (fp_text user "rows 25.4 mm apart" (at 26.67 -20.2) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.13))))\n'
                + "\n".join(silk) + "\n" + "\n".join(pads) + "\n)\n")


# -------------------------------------------------------------------- helpers
def text(board, s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(max(size * 0.15, 0.15)))      # JLCPCB prints lines from 0.15 mm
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
        txt.SetTextThickness(FromMM(max(size * 0.15, 0.15)))
        txt.SetMirrored(back)

    if name in ("U24", "Q1") or p["value"] in ("1k", "100p", "10k") or name in ("R14", "R15", "R16"):
        ref.SetVisible(False)                   # too small to label one by one: group labels instead
    elif p["fp"] == N.DIP24:                    # socket: name and type between the pin rows (the part's origin is pin 1)
        put(ref, 3.81 - 1.2, -13.97, 1.0, 90)
        put(val, 3.81 + 1.2, -13.97, 1.0, 90)
    elif name.startswith("U"):                  # chip: name and type inside the body outline
        big = p["fp"] != N.SO14
        upright = p["rot"] % 180 == 0           # long axis runs up the board
        off, size = (1.2, 1.0) if big else (0.8, 0.8)
        if upright:
            sign = 1 if back else -1
            put(ref, sign * off, 0, size, 90)
            put(val, -sign * off, 0, size, 90)
        else:
            put(ref, 0, off, size)
            put(val, 0, -off, size)
    elif name in ("A1", "J4", "J5", "JP1", "CN1") or p["value"] in ("100n", "220R"):
        ref.SetVisible(False)                   # labelled as a group instead
    elif name == "RN3":                         # upright along the board edge: named below its first pin
        put(ref, -0.5, -2.42, 0.8)
    elif name == "RN1":                         # lying across the far end: named beyond its last pin
        put(ref, 23.6, 0, 0.8)
    elif name == "RN2":                         # ... and this one before its first pin
        put(ref, -2.5, 0, 0.8, 90)
    elif name.startswith("SW"):
        put(ref, 0, 4.1, 0.8)
    elif name in ("C11", "R9", "R13"):
        put(ref, 0, 1.9, 0.8)
    elif name == "C12":
        put(ref, 2.0, 0, 0.8, 90)
    elif name == "R12":
        put(ref, 0, -1.9, 0.8)
    elif name in ("R11", "C14"):
        put(ref, -1.9, 0, 0.8, 90)
    elif name == "D3":
        put(ref, 3.6, 0, 0.8)
    elif name in ("C13", "D2"):                 # D2 is labelled "PWR"
        ref.SetVisible(False)
    elif name == "D1":
        put(ref, 6.0, 0, 0.8)
    elif name == "R10":
        put(ref, 0, 1.9, 0.8)


def place_decoupling(board, fps, netinfo):
    """One 100 nF capacitor at the end of each chip, beside its supply pin."""
    for p in N.PARTS:
        if "decouples" not in p:
            continue
        chip = next(q for q in N.PARTS if q["ref"] == p["decouples"])
        if p["ref"] in N.PLACE:                 # placed by hand (the socketed chips, the small Schmitt gate)
            fp = pcbnew.FootprintLoad(os.path.join(KICAD_FP, p["fp"][0] + ".pretty"), p["fp"][1])
            fp.SetReference(p["ref"]); fp.SetValue(p["value"]); fp.SetFPID(pcbnew.LIB_ID(*p["fp"]))
            put_footprint(board, fp, p["pos"], p["rot"], p["side"])
            fp.Reference().SetVisible(False)
            for pad in fp.Pads():
                pad.SetNet(netinfo[p["pins"][pad.GetNumber()]])
            fps[p["ref"]] = fp
            continue
        cfp = fps[chip["ref"]]
        cx, cy = board_xy(cfp.GetPosition())
        pts = [board_xy(pad.GetPosition()) for pad in cfp.Pads()]
        vpad = next(pad for pad in cfp.Pads() if pad.GetNumber() == str(N.PINS[chip["fp"]]))
        vx, vy = board_xy(vpad.GetPosition())
        ext_x = max(q[0] for q in pts) - min(q[0] for q in pts)
        ext_y = max(q[1] for q in pts) - min(q[1] for q in pts)
        if ext_x >= ext_y:                      # pin rows run along x
            end = math.copysign(ext_x / 2 + 0.6 + 1.45, vx - cx)
            pos = (cx + end, cy + (vy - cy) * 0.5)
            rot = 90
            want = (0, math.copysign(1, vy - cy))
        else:
            end = math.copysign(ext_y / 2 + 0.6 + 1.45, vy - cy)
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
      - the two pads of each push-button contact are linked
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
        if any(math.hypot(xb - hx, yu - hy) < N.HOLE_KEEPOUT + 0.5 for hx, hy in N.HOLES):
            return False                        # under a screw head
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

    def via(px, py, net=gnd):
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(VECTOR2I(FromMM(px), FromMM(py)))
        v.SetWidth(pcbnew.F_Cu, FromMM(0.8))
        v.SetDrill(FromMM(0.4))
        v.SetNet(net)
        v.SetLocked(True)
        board.Add(v)
        if net is gnd:
            vias.append((px, py))
        else:                                   # an obstacle for the ground vias
            pads.append(dict(x=px, y=py, hx=0.4, hy=0.4, net=net.GetNetname(), pad=None, fp=None,
                             layers={pcbnew.F_Cu, pcbnew.B_Cu}))

    def obstacle(layer, x1, y1, x2, y2, width, net):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.3))
        for i in range(n + 1):
            pads.append(dict(x=x1 + (x2 - x1) * i / n, y=y1 + (y2 - y1) * i / n, hx=width / 2, hy=width / 2,
                             net=net.GetNetname(), pad=None, fp=None, layers={layer}))

    def sheet(xb, yb):                          # board coordinates -> sheet millimetres
        return X0 + xb, Y0 + H - yb

    def path_clear(x1, y1, x2, y2, own, layer):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.15))
        return all(clear(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, 0.2, own, 0.2, layer) for i in range(n + 1))

    def pad_layer(p):
        return pcbnew.B_Cu if p["pad"].IsOnLayer(pcbnew.B_Cu) and not p["pad"].IsOnLayer(pcbnew.F_Cu) else pcbnew.F_Cu

    # --- same-numbered pads that belong together: button contacts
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
    # --- neighbouring J1 pins on the same supply (the two 3V3 pins)
    a1 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "A1")
    j1 = sorted((pad for pad in a1.Pads() if pad.GetNumber().startswith("J1_")), key=lambda q: int(q.GetNumber()[3:]))
    for q1, q2 in zip(j1, j1[1:]):
        if q1.GetNetname() == q2.GetNetname() and q1.GetNetname() not in ("", "GND"):
            a, b = q1.GetPosition(), q2.GetPosition()
            track(pcbnew.F_Cu, mm(a.x), mm(a.y), mm(b.x), mm(b.y), q1.GetNet())
            links += 1
    # --- pads that sit next to each other on the same signal (netlist.PRELINKS): one straight
    #     track, so the autorouter does not have to find it
    by_ref = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for r1, n1, r2, n2 in getattr(N, "PRELINKS", []):
        q1 = next(pad for pad in by_ref[r1].Pads() if pad.GetNumber() == n1)
        q2 = next(pad for pad in by_ref[r2].Pads() if pad.GetNumber() == n2)
        assert q1.GetNetname() == q2.GetNetname() != "", (r1, n1, r2, n2)
        a, b = q1.GetPosition(), q2.GetPosition()
        track(pcbnew.F_Cu, mm(a.x), mm(a.y), mm(b.x), mm(b.y), q1.GetNet(), 0.25)
        links += 1
        n = max(2, int(math.hypot(mm(b.x - a.x), mm(b.y - a.y)) / 0.3))
        for i in range(n + 1):
            pads.append(dict(x=mm(a.x) + mm(b.x - a.x) * i / n, y=mm(a.y) + mm(b.y - a.y) * i / n,
                             hx=0.125, hy=0.125, net=q1.GetNetname(), pad=None, fp=by_ref[r1], layers={pcbnew.F_Cu}))
    # --- the 5 V backbone (netlist.BACKBONE)
    bnet = netinfo[N.BACKBONE_NET]

    def snapped(layer, xb, yb):                 # onto the centre of a pad of the same net, if one is that close
        px, py = sheet(xb, yb)
        for q in pads:
            if (q["pad"] is not None and q["net"] == N.BACKBONE_NET and layer in q["layers"]
                    and math.hypot(q["x"] - px, q["y"] - py) < 0.3):
                return q["x"], q["y"]
        return px, py

    for side, width, pts in N.BACKBONE:
        layer = pcbnew.F_Cu if side == "F" else pcbnew.B_Cu
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            (x1, y1), (x2, y2) = snapped(layer, xa, ya), snapped(layer, xb, yb)
            track(layer, x1, y1, x2, y2, bnet, width)
            obstacle(layer, x1, y1, x2, y2, width, bnet)
    for xb, yb in N.BACKBONE_VIAS:
        via(*sheet(xb, yb), net=bnet)
    # --- capacitors on the other side of the board from their chip, under its supply pin:
    #     a via beside the pin joins the two. Left to itself the autorouter reaches such a
    #     capacitor from wherever the supply happens to pass, up to 30 mm of track away.
    def free(px, py, r, net, layers, own):
        for q in pads:
            if any(q is o for o in own) or not (layers & q["layers"]):
                continue
            if gap(px, py, r, q) < (0.1 if q["net"] == net else 0.2):
                return False
        return True

    def run_free(x1, y1, x2, y2, net, layer, own):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 0.1))
        return all(free(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, 0.2, net, {layer}, own) for i in range(n + 1))

    both = {pcbnew.F_Cu, pcbnew.B_Cu}
    for part in N.PARTS:
        if "decouples" not in part:
            continue
        rail = part["pins"]["1"]
        cap = next(q for q in pads if q["pad"] is not None and q["fp"].GetReference() == part["ref"] and q["net"] == rail)
        chips = [q for q in pads if q["pad"] is not None and q["fp"].GetReference() == part["decouples"] and q["net"] == rail
                 and q["pad"].GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
        if not chips or chips[0]["layers"] == cap["layers"]:
            continue                            # same side, or a socket pin that reaches both sides
        chip = min(chips, key=lambda q: math.hypot(q["x"] - cap["x"], q["y"] - cap["y"]))
        if any(q["pad"] is None and q["net"] == rail and gap(cap["x"], cap["y"], 0.0, q) <= 0 for q in pads):
            continue                            # the backbone already runs into this capacitor's pad
        cl, kl = next(iter(chip["layers"])), next(iter(cap["layers"]))
        fc = chip["fp"].GetPosition()
        along_x = chip["hx"] >= chip["hy"]
        u = (1.0 if mm(fc.x) >= chip["x"] else -1.0) if along_x else (1.0 if mm(fc.y) >= chip["y"] else -1.0)
        reach = chip["hx"] if along_x else chip["hy"]
        done = False
        for d_in in (0.25, 0.6, 1.0, 1.5, 2.1):
            for off in (0.0, 0.65, -0.65, 1.0, -1.0, 1.27, -1.27, 1.9, -1.9):
                a, b = u * (reach + 0.4 + d_in), off
                k = u * (reach + 0.3)
                vx, vy = (chip["x"] + a, chip["y"] + b) if along_x else (chip["x"] + b, chip["y"] + a)
                kx, ky = (chip["x"] + k, chip["y"]) if along_x else (chip["x"], chip["y"] + k)
                own = (chip, cap)
                if not on_board(vx, vy) or not free(vx, vy, 0.4, rail, both, ()):
                    continue                    # the via may not sit in a pad either, not even its own two
                if not (run_free(chip["x"], chip["y"], kx, ky, rail, cl, own) and run_free(kx, ky, vx, vy, rail, cl, own)
                        and run_free(cap["x"], cap["y"], vx, vy, rail, kl, own)):
                    continue
                net = netinfo[rail]
                via(vx, vy, net=net)
                for layer, pts in ((cl, [(chip["x"], chip["y"]), (kx, ky), (vx, vy)]), (kl, [(cap["x"], cap["y"]), (vx, vy)])):
                    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                        track(layer, x1, y1, x2, y2, net)
                        obstacle(layer, x1, y1, x2, y2, 0.4, net)
                links += 1
                done = True
                break
            if done:
                break
        if not done:
            print("no room for a via between %s and the supply pin of %s" % (part["ref"], part["decouples"]))
    # --- ground fingers: a track as wide as the finger, and two vias into the plane just
    #     above the finger area (a finger on top and the one under it share them)
    for p in list(pads):
        if p["pad"] is not None and p["fp"].GetReference() == "CN1" and p["net"] == "GND":
            vy = Y0 + H - 9.7
            for vx in (p["x"] - 0.5, p["x"] + 0.5):
                if not any(abs(vx - a) < 0.1 and abs(vy - b) < 0.1 for a, b in vias):
                    via(vx, vy)
            track(pad_layer(p), p["x"], p["y"], p["x"], vy, gnd, 1.4)
            obstacle(pad_layer(p), p["x"], p["y"], p["x"], vy, 1.4, gnd)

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
        if not done:                            # last resort: join the neighbouring ground pad of the same part
            for q in pads:
                if (q["pad"] is not None and q is not p and q["fp"] is p["fp"] and q["net"] == "GND"
                        and pad_layer(q) == layer and math.hypot(q["x"] - p["x"], q["y"] - p["y"]) < 1.4):
                    track(layer, p["x"], p["y"], q["x"], q["y"], gnd)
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
        if p["ref"] == "J4":
            for g in list(fp.GraphicalItems()):
                if g.GetLayer() == pcbnew.F_SilkS:
                    fp.Remove(g)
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
    text(board, "C64 ESP32 CART rev %s" % N.REV, 44.3, 28.6, 0.8)
    text(board, "this side up - into the C64", 31.0, 9.4, 0.9)
    # No text under 0.8 mm: smaller ones print blurred. The SD pin names stand upright
    # between the sockets of U21/U22 and the header's pads; the header's own outline
    # is left off the silkscreen to make room for them.
    text(board, "small caps by the chips: 100n", 17.0, 83.3, 0.8)
    for i, s in enumerate(("G", "V", "MI", "MO", "CK", "CS")):      # SD header, pin by pin
        text(board, s, 55.47, 69.3 - 2.54 * i, 0.8, F, 90)
    text(board, "PWR", 56.6, 84.8, 0.8)
    text(board, "DEBUG", 37.5, 94.9, 0.8)
    text(board, "R1-R8 R14-R16: 220R", 17.0, 86.0, 0.8)
    text(board, "RN1 RN2 RN3: 10k x8", 17.0, 88.6, 0.8)
    text(board, "U21 U22: pin 1 here", 48.9, 94.9, 0.8)
    text(board, "%s rev %s - untested prototype" % (N.NAME, N.REV), 38.85, 60.5, 0.8, B, 90)
    text(board, "R17-R21 1k, C24 100p", 55.28, 48.0, 0.8, B, 90)
    text(board, "R22-R26 10k", 55.28, 73.5, 0.8, B, 90)
    text(board, "small caps: 100n", 21.0, 57.25, 0.8, B)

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

    # No copper under the screw heads: a scraped solder mask must not short anything.
    for hx, hy in N.HOLES:
        k = pcbnew.ZONE(board)
        k.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        for layer in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            ls.AddLayer(layer)
        k.SetLayerSet(ls)
        k.SetDoNotAllowTracks(True)
        k.SetDoNotAllowVias(True)
        k.SetDoNotAllowCopperPour(True)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        k.Outline().NewOutline()
        for i in range(24):
            a = 2 * math.pi * i / 24
            k.Outline().Append(P(hx + N.HOLE_KEEPOUT * math.cos(a), hy + N.HOLE_KEEPOUT * math.sin(a)))
        board.Add(k)

    out = os.path.join(HERE, "cart.kicad_pcb")
    pcbnew.SaveBoard(out, board)

    # Project file: net classes and manufacturing limits. Signal tracks 0.15 mm with 0.15 mm
    # clearance and 0.6 mm vias with a 0.3 mm hole. JLCPCB's limits for four layers are
    # 0.09 / 0.09 mm and 0.15 mm of copper around a hole; holes under 0.3 mm cost extra
    # (their order form: about 37 dollars for 0.25 mm).
    default = dict(name="Default", clearance=0.15, track_width=0.15, via_diameter=0.6, via_drill=0.3,
                   microvia_diameter=0.3, microvia_drill=0.1, diff_pair_gap=0.25, diff_pair_width=0.2,
                   diff_pair_via_gap=0.25, bus_width=12, wire_width=6, line_style=0, priority=2147483647,
                   pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)")
    power = dict(default, name="Power", track_width=0.4, via_diameter=0.8, via_drill=0.4, priority=0)
    pro = {
        "board": {"design_settings": {
            "rules": {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.5,
                      "min_via_annular_width": 0.15, "min_through_hole_diameter": 0.3,
                      "min_copper_edge_clearance": 0.0,     # enforced by cart.kicad_dru instead
                      "min_hole_to_hole": 0.25,              # JLCPCB: via hole to via hole 0.2 mm
                      "min_hole_clearance": 0.25, "min_silk_clearance": 0.0,
                      "min_text_height": 0.6, "min_text_thickness": 0.08,
                      "min_resolved_spokes": 1},
            "track_widths": [0.0, 0.15, 0.4, 1.0],
            "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3}],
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
