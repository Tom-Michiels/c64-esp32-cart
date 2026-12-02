"""Autoroute cart.kicad_pcb with Freerouting, then add ground pours.

  KiCad-python route.py export     -> out/cart.dsn
  java -jar tools/freerouting-1.9.0.jar -de out/cart.dsn -do out/cart.ses -mp 300
  KiCad-python route.py import     -> cart.kicad_pcb (routed, zones filled)
"""
import os
import sys

import pcbnew
from pcbnew import FromMM, VECTOR2I

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import netlist as N  # noqa: E402
from gen_board import P, HERE  # noqa: E402

PCB = os.path.join(HERE, "cart.kicad_pcb")
DSN = os.path.join(HERE, "out", "cart.dsn")
SES = os.path.join(HERE, "out", "cart.ses")


def add_ground_pour(board):
    """Ground pours on every layer, tied to the inner plane with stitching vias.

    Tracks cut the pours into pieces. First fill with every piece kept and
    drop a via wherever all four layers have ground copper; then fill again and let
    KiCad delete whatever is still not connected to ground."""
    gnd = board.FindNet("GND")
    y_lo = 9.0                                      # stay clear of the finger area
    W, H = N.BOARD_W, N.BOARD_H
    pts = N.inner_polygon(0.5, y_lo)
    zones = []
    for z in board.Zones():                         # the inner ground plane from gen_board.py
        if not z.GetIsRuleArea():
            zones.append((z.GetLayer(), z))
    for layer in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(gnd)
        z.SetZoneName("GND")
        outline = z.Outline()
        outline.NewOutline()
        for x, y in pts:
            outline.Append(P(x, y))
        z.SetLocalClearance(FromMM(0.3))
        z.SetMinThickness(FromMM(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(FromMM(0.3))
        z.SetThermalReliefSpokeWidth(FromMM(0.4))
        board.Add(z)
        zones.append((layer, z))
    for _, z in zones:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    fill = pcbnew.ZONES()
    for _, z in zones:
        fill.append(z)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(fill)

    import math
    ring = [(0.0, 0.0)] + [(0.8 * math.cos(a * math.pi / 4), 0.8 * math.sin(a * math.pi / 4)) for a in range(8)]
    placed = 0
    stitch = []
    existing = [t.GetPosition() for t in board.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    step = 3.0
    y = y_lo + 1.5
    while y < H - 1.5:
        x = 1.5
        while x < W - 1.5:
            ok = all(z.HitTestFilledArea(layer, P(x + dx, y + dy), 0)
                     for layer, z in zones for dx, dy in ring)
            here = P(x, y)
            ok = ok and all(math.hypot(here.x - q.x, here.y - q.y) > FromMM(1.3) for q in existing)
            ok = ok and all(math.hypot(x - hx, y - hy) > N.HOLE_KEEPOUT + 0.5 for hx, hy in N.HOLES)
            if ok:
                v = pcbnew.PCB_VIA(board)
                v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetPosition(P(x, y))
                v.SetWidth(pcbnew.F_Cu, FromMM(0.8))
                v.SetDrill(FromMM(0.4))
                v.SetNet(gnd)
                board.Add(v)
                stitch.append(v)
                placed += 1
            x += step
        y += step
    for _, z in zones:
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    filler.Fill(fill)
    # A via that sat in a piece which got deleted on either side is useless: drop it.
    for v in stitch:
        if not all(z.HitTestFilledArea(layer, v.GetPosition(), 0) for layer, z in zones):
            board.Remove(v)
            placed -= 1
    filler.Fill(fill)
    print("ground pours filled, %d stitching vias" % placed)


def shrink_boundary(inset=0.35):
    """Give the router a board outline pulled in from the real edge, so that
    no track ends up closer to the edge than the 0.4 mm design rule (its own
    track-to-edge distance comes on top). The finger edge stays where it is."""
    import re
    pts = N.inner_polygon(inset, 0.0)
    coords = []
    for x, y in pts + pts[:1]:
        p = P(x, y)
        coords.append("%d %d" % (round(pcbnew.ToMM(p.x) * 1000), -round(pcbnew.ToMM(p.y) * 1000)))
    text = open(DSN).read()
    new, n = re.subn(r"\(boundary\s*\(path pcb 0[^)]*\)\s*\)",
                     "(boundary\n      (path pcb 0  " + "  ".join(coords) + ")\n    )", text, count=1)
    if n != 1:
        raise SystemExit("could not find the board boundary in the DSN file")
    open(DSN, "w").write(new)


def main():
    cmd = sys.argv[1]
    board = pcbnew.LoadBoard(PCB)
    if cmd == "export":
        os.makedirs(os.path.dirname(DSN), exist_ok=True)
        if not pcbnew.ExportSpecctraDSN(board, DSN):
            raise SystemExit("DSN export failed")
        shrink_boundary()
        print("wrote", DSN)
    elif cmd == "import":
        if not pcbnew.ImportSpecctraSES(board, SES):
            raise SystemExit("SES import failed")
        tracks = [t for t in board.GetTracks()]
        vias = sum(1 for t in tracks if t.Type() == pcbnew.PCB_VIA_T)
        print("imported %d track segments, %d vias" % (len(tracks) - vias, vias))
        # The router now and then leaves a stub a fraction of a track width long: remove those.
        board.BuildConnectivity()
        conn = board.GetConnectivity()
        stubs = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetLength() < FromMM(0.2)
                 and conn.TestTrackEndpointDangling(t, True)]
        for t in stubs:
            board.Remove(t)
        if stubs:
            print("removed %d dangling stub(s)" % len(stubs))
        add_ground_pour(board)
        pcbnew.SaveBoard(PCB, board)
        print("saved", PCB)


if __name__ == "__main__":
    main()
