#!/usr/bin/env python3
"""Enclosure for the C64 ESP32 cartridge, as SolidCraft command scripts.

    python3 gen_case.py            writes build/top.json, bottom.json, button.json
    ./build.sh                     runs them through solidcraft-cli (STEP, STL, pictures)

Coordinates are the board's own (hardware/netlist.py): x to the right, y away
from the C64 (the finger edge is y = 0), seen from the component side; z is up
with z = 0 on the top face of the board. All sizes in mm.

The numbers under "your C64" and "your dev board" are assumptions until
measured; change them here and build again.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hardware"))
import netlist as N  # noqa: E402

# ---------------------------------------------------------------- your C64 (breadbin)
C64_WALL_Y = 19.0      # from the finger edge of the plugged-in board to the outside of the C64's rear wall
C64_GAP = 0.8          # air between that wall and the tall part of the case
DESK_TO_PCB_TOP = 18.0  # from the desk up to the top face of the plugged-in board
BUMPER_D, BUMPER_H = 11.1, 5.0    # stick-on rubber foot (3M Bumpon SJ5303 clear, or SJ5003)

# ---------------------------------------------------------------- your dev board, on its sockets
SOCKET_H = 8.5         # pin socket body (Samtec SSW)
HEADER_H = 2.54        # plastic of the dev board's own pin strips
DEV_PCB_T = 1.6
DEV_TOP_PARTS = 3.2    # module shield and USB-C sockets above the dev board
USB_X = (12.37, 23.07)  # centres of the two USB-C sockets (from the seller's drawing, +-0.5)
USB_PLUG_W, USB_PLUG_H = 13.0, 8.0   # room for a plug's moulded grip

# ---------------------------------------------------------------- the board
PCB_W, PCB_L, PCB_T = N.BOARD_W, N.BOARD_H, 1.6
HOLES = N.HOLES                                  # M3 screws
BUTTONS = [N.PLACE[r][:2] for r in ("SW1", "SW2", "SW3")]
SWITCH_H = 4.3                                   # top of the push button's plunger above the board
BELOW = 3.4                                      # tallest part under the board, with some air
NECK_ABOVE = 3.3                                 # room over the low chips near the fingers

# ---------------------------------------------------------------- the case
CLR = 0.4              # board edge to wall
WALL = 2.2
R_BACK = 3.0           # outside radius of the two far corners
R_FRONT = 2.0          # outside radius of the tall part's corners at the C64
R_NECK = 1.0
CH_TOP = 1.2           # bevel of the top rim
CH_BOTTOM = 1.0
NECK_Y = 11.0          # where the case starts; the fingers end at 8 mm
LIP_H, LIP_T, LIP_GAP = 1.5, 1.0, 0.15           # the lower shell's rim that the upper shell sits over
BOSS_TOP_D, BOSS_BOT_D = 5.6, 7.0
SCREW_D, HEAD_D, HEAD_H = 3.4, 6.0, 3.3          # M3 socket head cap screw
NUT_AF, NUT_H = 5.7, 2.8                         # M3 nut pocket (5.5 mm across flats, 2.4 thick)
FOOT_D = 11.0
KEY, KEY_HOLE, KEY_FLANGE, KEY_FLANGE_H, KEY_PROUD = 5.8, 6.2, 8.0, 1.2, 0.4   # square keys
BAY_MARGIN, BAY_D = 5.0, 0.6                # sunk field around the three keys
GUIDE_H = 3.0                               # thicker roof under the keys, to guide them
GROOVE_W, GROOVE_D, GROOVE_PITCH, GROOVES, GROOVE_Y = 1.6, 0.9, 3.4, 5, 76.4   # grip ribs across the far end
BAND_Z, BAND_W = 7.6, 1.0                   # one groove all round the upper shell
LABEL = (6.5, 37.5, 51.9, 72.5)             # sunk label field on the lid: x0, y0, x1, y1
LABEL_D, TEXT_D = 0.5, 0.4
FONT_TITLE, FONT = "Futura Condensed ExtraBold", "Futura"

# ---------------------------------------------------------------- derived
X0, X1 = -CLR - WALL, PCB_W + CLR + WALL
Y_FRONT = C64_WALL_Y + C64_GAP
Y_BACK = PCB_L + CLR + WALL
DEV_PCB_TOP = SOCKET_H + HEADER_H + DEV_PCB_T
USB_Z = DEV_PCB_TOP + DEV_TOP_PARTS / 2
Z_IN_TOP = max(DEV_PCB_TOP + DEV_TOP_PARTS, USB_Z + USB_PLUG_H / 2) + 0.8
Z_TOP = Z_IN_TOP + WALL
Z_NECK = NECK_ABOVE + WALL
Z_IN_BOT = -PCB_T - BELOW
Z_BOT = Z_IN_BOT - WALL
Z_DESK = -DESK_TO_PCB_TOP
Z_FOOT = Z_DESK + BUMPER_H
XM = PCB_W / 2
SCREW_LEN = (Z_TOP - HEAD_H) - (Z_FOOT + NUT_H - 2.0)


def r3(v):
    return round(v, 3)


def box(name, x0, y0, z0, x1, y1, z1, op=None, target=None, body=None):
    p = {"corner": [r3(x0), r3(y0), r3(z0)], "length": r3(x1 - x0), "width": r3(y1 - y0), "height": r3(z1 - z0), "name": name}
    if op:
        p["operation"] = op
    if target:
        p["targets"] = [target]
    if body:
        p["body_name"] = body
    return {"command": "solid.box", "params": p}


def cyl(name, x, y, z0, z1, d, op, target=None, body=None):
    p = {"diameter": r3(d), "height": r3(z1 - z0), "base": [r3(x), r3(y), r3(z0)], "operation": op, "name": name}
    if target:
        p["targets"] = [target]
    if body:
        p["body_name"] = body
    return {"command": "solid.cylinder", "params": p}


def fillet(name, edges, radius, body):
    return {"command": "solid.fillet", "params": {"edges": [[r3(a) for a in e] for e in edges], "radius": radius, "body": body, "name": name}}


def sketch(name, plane="XY", offset=0.0):
    return {"command": "sketch.create", "params": {"plane": plane, "offset": r3(offset), "name": name}}


FINISH = {"command": "sketch.finish", "params": {}}


def chamfer(name, edges, distance, body, chain=True):
    return {"command": "solid.chamfer", "params": {"edges": [[r3(a) for a in e] for e in edges], "distance": distance, "body": body,
                                                   "tangent_chain": chain, "name": name}}


def rounded_rect(x0, y0, x1, y1, r):
    return {"command": "sketch.rectangle.rounded", "params": {"p0": [r3(x0), r3(y0)], "p1": [r3(x1), r3(y1)], "radius": r3(r)}}


def rect(x0, y0, x1, y1):
    return {"command": "sketch.rectangle.two_point", "params": {"p0": [r3(x0), r3(y0)], "p1": [r3(x1), r3(y1)]}}


def text(t, x, y, h, font, align="left", **kw):
    return {"command": "sketch.text", "params": dict(text=t, at=[r3(x), r3(y)], height=h, font=font, align=align, **kw)}


def top_shell():
    B = "Top"
    (bxa, by), (bxb, _) = BUTTONS[0], BUTTONS[-1]
    c = [
        box("TopBlock", X0, Y_FRONT, 0, X1, Y_BACK, Z_TOP, body=B),
        box("TopNeck", X0, NECK_Y, 0, X1, Y_FRONT + 1.0, Z_NECK, op="join", target=B),
        fillet("TopBackCorners", [(X0, Y_BACK, Z_TOP / 2), (X1, Y_BACK, Z_TOP / 2)], R_BACK, B),
        fillet("TopFrontCorners", [(X0, Y_FRONT, (Z_TOP + Z_NECK) / 2), (X1, Y_FRONT, (Z_TOP + Z_NECK) / 2)], R_FRONT, B),
        fillet("TopNeckCorners", [(X0, NECK_Y, Z_NECK / 2), (X1, NECK_Y, Z_NECK / 2)], R_NECK, B),
        {"command": "solid.shell", "params": {"faces": [[r3(XM), 60.0, 0.0]], "thickness": WALL, "body": B, "name": "TopHollow"}},
        # after hollowing: a bevel that runs round the small corners cannot be hollowed
        chamfer("TopRim", [(XM, Y_BACK, Z_TOP)], CH_TOP, B),
        # the end of the neck is open: the board comes out there
        box("TopNeckOpen", -CLR, NECK_Y - 0.5, -0.1, PCB_W + CLR, NECK_Y + WALL + 0.1, NECK_ABOVE, op="cut", target=B),
    ]
    # a tube under each screw that presses the board down, with a web to the side wall
    for i, (hx, hy) in enumerate(HOLES):
        c.append(cyl("TopBoss%d" % (i + 1), hx, hy, 0, Z_IN_TOP + 0.5, BOSS_TOP_D, "join", B))
        xa, xb = (-CLR - 0.3, hx) if hx < XM else (hx, PCB_W + CLR + 0.3)
        c.append(box("TopWeb%d" % (i + 1), xa, hy - 0.75, LIP_H + 0.3, xb, hy + 0.75, Z_IN_TOP + 0.5, op="join", target=B))
    # the rim of the lower shell goes inside this one
    c += [sketch("TopRabbetSketch"),
          rounded_rect(-CLR - LIP_T - LIP_GAP, 0.0, PCB_W + CLR + LIP_T + LIP_GAP, PCB_L + CLR + LIP_T + LIP_GAP, R_BACK - WALL + LIP_T + LIP_GAP),
          FINISH,
          {"command": "solid.extrude", "params": {"distance": LIP_H + 0.1, "operation": "cut", "targets": [B], "name": "TopRabbet"}}]
    # three square keys in a sunk field: a thicker roof under it guides them
    c += [box("KeyGuide", bxa - BAY_MARGIN - 1.9, Y_FRONT + WALL - 0.5, Z_IN_TOP - GUIDE_H, bxb + BAY_MARGIN, by + KEY_HOLE / 2 + 1.3, Z_IN_TOP + 0.5, op="join", target=B),
          sketch("BaySketch", "XY", Z_TOP),
          rounded_rect(bxa - BAY_MARGIN, by - BAY_MARGIN + 0.4, bxb + BAY_MARGIN, by + BAY_MARGIN - 0.4, 1.0),
          FINISH,
          {"command": "solid.extrude", "params": {"distance": BAY_D, "direction": "negative", "operation": "cut", "targets": [B], "name": "KeyBay"}}]
    for i, (bx, by) in enumerate(BUTTONS):
        c.append(box("KeyHole%d" % (i + 1), bx - KEY_HOLE / 2, by - KEY_HOLE / 2, Z_IN_TOP - GUIDE_H - 1, bx + KEY_HOLE / 2, by + KEY_HOLE / 2, Z_TOP + 1, op="cut", target=B))
    # screws: M3 socket heads sunk into the top
    for i, (hx, hy) in enumerate(HOLES):
        c.append({"command": "solid.hole", "params": {"position": [r3(hx), r3(hy), r3(Z_TOP)], "diameter": SCREW_D, "type": "counterbore",
                                                      "cb_diameter": HEAD_D, "cb_depth": HEAD_H, "body": B, "name": "TopScrew%d" % (i + 1)}})
    # one opening for both USB-C plugs, in the far wall
    xa, xb = min(USB_X) - USB_PLUG_W / 2, max(USB_X) + USB_PLUG_W / 2
    c += [sketch("UsbSketch", "XZ", Y_BACK),
          {"command": "sketch.slot.overall", "params": {"p0": [r3(xa), r3(-USB_Z)], "p1": [r3(xb), r3(-USB_Z)], "width": USB_PLUG_H}},
          FINISH,
          {"command": "solid.extrude", "params": {"distance": WALL + 0.4, "direction": "negative", "operation": "cut", "targets": [B], "name": "UsbOpening"}}]
    return c + style_top(B)


def style_top(B):
    """What makes it look like a cartridge of the time: grip ribs, a label field, stripes."""
    (bxa, by), (bxb, _) = BUTTONS[0], BUTTONS[-1]
    c = [chamfer("NeckRoofEdges", [(XM, NECK_Y, Z_NECK)], 0.8, B)]
    # grip ribs: grooves across the lid at the far end that run on down both sides
    for k in range(GROOVES):
        y = GROOVE_Y + k * GROOVE_PITCH
        c += [box("RibTop%d" % (k + 1), X0 - 1, y, Z_TOP - GROOVE_D, X1 + 1, y + GROOVE_W, Z_TOP + 1, op="cut", target=B),
              box("RibLeft%d" % (k + 1), X0 - 1, y, BAND_Z + BAND_W + 1.6, X0 + GROOVE_D, y + GROOVE_W, Z_TOP + 1, op="cut", target=B),
              box("RibRight%d" % (k + 1), X1 - GROOVE_D, y, BAND_Z + BAND_W + 1.6, X1 + 1, y + GROOVE_W, Z_TOP + 1, op="cut", target=B)]
    # one groove all round, like the seam line of a moulded shell
    c += [sketch("BandSketch", "XY", BAND_Z),
          rect(X0 - 3, Y_FRONT - 3, X1 + 3, Y_BACK + 3),
          rounded_rect(X0 + GROOVE_D, Y_FRONT + GROOVE_D, X1 - GROOVE_D, Y_BACK - GROOVE_D, 1.5),
          FINISH,
          {"command": "solid.extrude", "params": {"distance": BAND_W, "operation": "cut", "targets": [B], "profiles": [{"point": [r3(X0 - 1.5), 60.0]}], "name": "Band"}}]
    # the label field, sunk into the lid, with name and stripes engraved in it
    lx0, ly0, lx1, ly1 = LABEL
    c += [sketch("LabelSketch", "XY", Z_TOP),
          rounded_rect(lx0, ly0, lx1, ly1, 1.5),
          FINISH,
          {"command": "solid.extrude", "params": {"distance": LABEL_D, "direction": "negative", "operation": "cut", "targets": [B], "name": "LabelField"}},
          sketch("LabelArt", "XY", Z_TOP - LABEL_D),
          text("C64 ESP32", lx0 + 3.5, ly1 - 12.0, 6.0, FONT_TITLE, italic=True, letter_spacing=0.2)]
    y = ly1 - 16.0
    for k, t in enumerate((2.2, 1.6, 1.1, 0.7)):                 # stripes that thin out downwards
        c.append(rect(lx0 + 3.5, y - t, lx1 - 3.5, y))
        y -= t + 1.0
    c += [text("EXPANSION CARTRIDGE", lx0 + 3.5, ly0 + 3.2, 2.0, FONT, bold=True, letter_spacing=0.25),
          FINISH,
          {"command": "solid.emboss", "params": {"sketch": "LabelArt", "depth": TEXT_D, "mode": "deboss", "targets": [B],
                                                  "face": [r3(lx1 - 2.0), r3(ly1 - 2.0), r3(Z_TOP - LABEL_D)], "name": "LabelEngraving"}},
          sketch("KeyNumbers", "XY", Z_TOP)]
    for i, (bx, by) in enumerate(BUTTONS):
        c.append(text(str(i + 1), bx, by + BAY_MARGIN - 0.4 + 1.3, 2.6, FONT, align="center", bold=True))
    c += [FINISH,
          {"command": "solid.emboss", "params": {"sketch": "KeyNumbers", "depth": TEXT_D, "mode": "deboss", "targets": [B],
                                                  "face": [r3(XM + 20), r3(by), r3(Z_TOP)], "name": "NumberEngraving"}}]
    return c


def bottom_shell():
    B = "Bottom"
    c = [
        box("BottomBlock", X0, NECK_Y, Z_BOT, X1, Y_BACK, 0, body=B),
        fillet("BottomBackCorners", [(X0, Y_BACK, Z_BOT / 2), (X1, Y_BACK, Z_BOT / 2)], R_BACK, B),
        fillet("BottomNeckCorners", [(X0, NECK_Y, Z_BOT / 2), (X1, NECK_Y, Z_BOT / 2)], R_NECK, B),
        {"command": "solid.shell", "params": {"faces": [[r3(XM), 60.0, 0.0]], "thickness": WALL, "body": B, "name": "BottomHollow"}},
        # after hollowing: a rim rounding that passes the small neck corners cannot be hollowed
        chamfer("BottomRim", [(XM, Y_BACK, Z_BOT)], CH_BOTTOM, B),
        box("BottomNeckOpen", -CLR, NECK_Y - 0.5, Z_IN_BOT, PCB_W + CLR, NECK_Y + WALL + 0.1, 0.1, op="cut", target=B),
        # the rim that the upper shell sits over
        sketch("LipSketch"),
        rounded_rect(-CLR - LIP_T, NECK_Y, PCB_W + CLR + LIP_T, PCB_L + CLR + LIP_T, R_BACK - WALL + LIP_T),
        rounded_rect(-CLR, NECK_Y - 4, PCB_W + CLR, PCB_L + CLR, R_BACK - WALL),
        FINISH,
        {"command": "solid.extrude", "params": {"distance": LIP_H, "operation": "join", "targets": [B], "profiles": [{"point": [r3(-CLR - LIP_T / 2), 60.0]}], "name": "Lip"}},
    ]
    for i, (hx, hy) in enumerate(HOLES):
        c.append(cyl("BottomBoss%d" % (i + 1), hx, hy, Z_IN_BOT - 0.3, -PCB_T, BOSS_BOT_D, "join", B))
        # tie the post into the side wall: a post that only just touches the wall leaves a knife-edge gap
        xa, xb = (-CLR - 0.4, hx) if hx < XM else (hx, PCB_W + CLR + 0.4)
        c.append(box("BottomWeb%d" % (i + 1), xa, hy - 1.6, Z_IN_BOT - 0.3, xb, hy + 1.6, -PCB_T, op="join", target=B))
        c.append(cyl("Foot%d" % (i + 1), hx, hy, Z_FOOT, Z_BOT + 0.3, FOOT_D, "join", B))
    for i, (hx, hy) in enumerate(HOLES):
        c.append(cyl("BottomScrew%d" % (i + 1), hx, hy, Z_FOOT - 1, -PCB_T + 1, SCREW_D, "cut", B))
    c.append(sketch("NutSketch", "XY", Z_FOOT))
    for hx, hy in HOLES:
        c.append({"command": "sketch.polygon.circumscribed", "params": {"center": [r3(hx), r3(hy)], "diameter": NUT_AF, "sides": 6}})
    c += [FINISH, {"command": "solid.extrude", "params": {"distance": NUT_H, "operation": "cut", "targets": [B], "name": "NutPockets"}}]
    return c


def key(name, bx, by):
    """A square key: a pin that rests on the push button, with a collar that keeps it in the case."""
    z0, z1 = SWITCH_H + 0.15, Z_TOP + KEY_PROUD
    zf = Z_IN_TOP - GUIDE_H - 0.1
    h, f = KEY / 2, KEY_FLANGE / 2
    return [box(name + "Pin", bx - h, by - h, z0, bx + h, by + h, z1, body=name),
            box(name + "Collar", bx - f, by - f, zf - KEY_FLANGE_H, bx + f, by + f, zf, op="join", target=name),
            chamfer(name + "Top", [(bx + h, by, z1), (bx - h, by, z1), (bx, by + h, z1), (bx, by - h, z1)], 0.6, name, chain=False)]


def button_cap():
    return key("Cap", *BUTTONS[0])


def caps():
    """The three keys in place (one is printed three times)."""
    c = []
    for i, (bx, by) in enumerate(BUTTONS):
        c += key("Cap%d" % (i + 1), bx, by)
    return c


def dev_board(plugs=True):
    """The ESP32 dev board on its sockets as plain blocks, for checking the fit and for pictures."""
    j1x = N.PLACE["A1"][0]
    j3x = j1x - N.DEVKIT_ROW
    y1 = N.PLACE["A1"][1]                       # pin 1
    ya, yb = y1 - N.DEVKIT_END, y1 + 21 * 2.54 + N.DEVKIT_END
    xa, xb = (j1x + j3x) / 2 - N.DEVKIT_W / 2, (j1x + j3x) / 2 + N.DEVKIT_W / 2
    zb = SOCKET_H + HEADER_H
    xm = (j1x + j3x) / 2
    c = []
    for n, x in (("J1", j1x), ("J3", j3x)):
        c.append(box("Socket" + n, x - 1.27, y1 - 1.27, 0, x + 1.27, y1 + 21 * 2.54 + 1.27, SOCKET_H, body="Socket" + n))
        c.append(box("Header" + n, x - 1.27, y1 - 1.27, SOCKET_H, x + 1.27, y1 + 21 * 2.54 + 1.27, zb, body="Header" + n))
    c += [box("DevPcb", xa, ya, zb, xb, yb, DEV_PCB_TOP, body="DevPcb"),
          box("ModulePcb", xm - 9, ya - N.DEVKIT_ANT, DEV_PCB_TOP, xm + 9, ya - N.DEVKIT_ANT + 25.5, DEV_PCB_TOP + 0.8, body="ModulePcb"),
          box("ModuleShield", xm - 8.3, ya + 0.4, DEV_PCB_TOP + 0.8, xm + 8.3, ya - N.DEVKIT_ANT + 24.7, DEV_PCB_TOP + DEV_TOP_PARTS, body="ModuleShield")]
    for i, ux in enumerate(USB_X):
        c.append(box("Usb%d" % (i + 1), ux - 4.47, yb - 7.0, DEV_PCB_TOP, ux + 4.47, yb + 0.3, DEV_PCB_TOP + DEV_TOP_PARTS, body="Usb%d" % (i + 1)))
        if plugs:
            c.append(box("Plug%d" % (i + 1), ux - 6.175, yb + 0.8, USB_Z - 3.25, ux + 6.175, yb + 30, USB_Z + 3.25, body="Plug%d" % (i + 1)))
    return c


def memories():
    """The two large memory chips under the board as plain blocks: KiCad has no 3D model for
    their package, so its board model leaves them out. 20.5 x 14.1 mm over the leads,
    3.0 mm high at most (package drawing in hardware/verify/pins/notes.md)."""
    c = []
    for ref in ("U17", "U18"):
        x, y, rot, side = N.PLACE[ref]
        assert side == "B" and rot % 180 == 90      # lying across the board
        c.append(box("Mem" + ref, x - 10.25, y - 7.05, -PCB_T - 3.0, x + 10.25, y + 7.05, -PCB_T, body="Mem" + ref))
    return c


def hardware_and_looks():
    """Screws, rubber feet and materials, for the pictures only."""
    c = []
    for i, (hx, hy) in enumerate(HOLES):
        n = "Screw%d" % (i + 1)
        c += [cyl(n + "Head", hx, hy, Z_TOP - HEAD_H, Z_TOP - 0.3, 5.5, "new", body=n),
              cyl(n + "Socket", hx, hy, Z_TOP - 1.9, Z_TOP, 2.9, "cut", n),
              cyl("Bumper%d" % (i + 1), hx, hy, Z_DESK, Z_FOOT, BUMPER_D, "new", body="Bumper%d" % (i + 1)),
              fillet("BumperRound%d" % (i + 1), [(hx + BUMPER_D / 2, hy, Z_DESK)], 3.5, "Bumper%d" % (i + 1))]
    fingers = []                                   # KiCad's model leaves the gold fingers out
    for i in range(22):
        for side, z0 in (("T", 0.0), ("B", -1.51 - 0.04)):
            n = "Finger%s%d" % (side, i + 1)
            fingers.append(n)
            c.append(box(n, 2.54 * (i + 1) - 0.762, 0.2, z0, 2.54 * (i + 1) + 0.762, 7.9, z0 + 0.04, body=n))
    look = lambda bodies, **kw: {"command": "appearance.assign", "params": dict(bodies=bodies, **kw)}
    c += [look(["Top", "Bottom", "Cap1", "Cap2", "Cap3"], color="#5a4c44", opacity=0.4),
          look(["Bumper%d" % i for i in (1, 2, 3, 4)], color="#e8e8e4", opacity=0.45),
          look(["Screw%d" % i for i in (1, 2, 3, 4)], color="#2a2a2c", pbr={"metallic": 1, "roughness": 0.35, "dielectric_ior": 1.5}),
          look(["SocketJ1", "SocketJ3", "HeaderJ1", "HeaderJ3"], color="#18181a", pbr={"metallic": 0, "roughness": 0.5, "dielectric_ior": 1.5}),
          look(["DevPcb", "ModulePcb"], color="#101114", pbr={"metallic": 0, "roughness": 0.45, "dielectric_ior": 1.5}),
          look(["ModuleShield", "Usb1", "Usb2"], color="#c9ccd0", pbr={"metallic": 1, "roughness": 0.3, "dielectric_ior": 1.5}),
          look(fingers, color="#d4a82c", pbr={"metallic": 1, "roughness": 0.3, "dielectric_ior": 1.5}),
          look(["cart_PCB"], color="#14633a", pbr={"metallic": 0, "roughness": 0.35, "dielectric_ior": 1.5})]
    return c


def assembly(check=True):
    c = top_shell() + bottom_shell() + caps() + dev_board(plugs=check) + (memories() if check else [])
    c += [{"command": "file.insert_step", "params": {"path": os.path.join(HERE, "board.step")}},
          # KiCad's STEP: sheet coordinates with y downwards and z = 0 on the bottom of the board
          {"command": "occurrence.move", "params": {"occurrence": "board:1", "space": "world", "translate": [-100.0, 140.0, -1.51], "move_grounded": True}}]
    if not check:
        c += hardware_and_looks()
    if check:
        mine = ["Top", "Bottom", "Cap1", "Cap2", "Cap3"]
        c.append({"command": "inspect.interference", "params": {"bodies": mine}})
        c.append({"command": "inspect.clearance", "params": {"bodies": mine, "clearance": 0.3, "skip_within": "component"}})
    return c


def write(name, commands):
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    with open(os.path.join(HERE, "build", name + ".json"), "w") as f:
        json.dump({"commands": commands}, f, indent=1)


if __name__ == "__main__":
    write("top", top_shell())
    write("bottom", bottom_shell())
    write("button", button_cap())
    write("assembly_check", assembly(True))
    write("assembly", assembly(False))
    print("case %.1f x %.1f mm, %.1f mm high over the dev board, neck %.1f mm high; M3 x %.0f screws" %
          (X1 - X0, Y_BACK - NECK_Y, Z_TOP - Z_BOT, Z_NECK - Z_BOT, SCREW_LEN))
    print("inside: %.1f mm above the board, %.1f mm below; foot %.1f mm long under the case" % (Z_IN_TOP, BELOW, Z_BOT - Z_FOOT))
