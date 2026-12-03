"""Autoroute cart.kicad_pcb with Freerouting, then add ground pours.

  KiCad-python route.py export     -> out/cart.dsn
  java -jar tools/freerouting-1.9.0.jar -de out/cart.dsn -do out/cart.ses -mp 300
  KiCad-python route.py import     -> cart.kicad_pcb (routed, zones filled; runs "pour" itself)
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


def tidy_junctions(board):
    """Make every junction a proper one. The router ends tracks on the body of the pre-laid
    backbone, and now and then lays a short track right on top of it.
      - a track that lies wholly on another track of the same net, layer and at least
        its width is removed
      - where a track ends on the centre line of another, that one is cut in two there,
        so that the end meets a corner and is not reported as dangling"""
    import math

    # Work on plain numbers: asking a track that has been taken off the board for its ends crashes.
    items = []
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_TRACE_T:
            a, c = t.GetStart(), t.GetEnd()
            items.append(dict(t=t, key=(t.GetNetCode(), t.GetLayer()), a=(a.x, a.y), c=(c.x, c.y), w=t.GetWidth(),
                              locked=t.IsLocked(), live=True))
    by = {}
    for it in items:
        by.setdefault(it["key"], []).append(it)

    def on(q, it, inside=False):
        """Is point q on the centre line of the track (to a micrometre)? inside: not at its ends."""
        a, c = it["a"], it["c"]
        L2 = (c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2
        if L2 == 0:
            return False
        k = ((q[0] - a[0]) * (c[0] - a[0]) + (q[1] - a[1]) * (c[1] - a[1])) / L2
        if k < 0.0 or k > 1.0:
            return False
        if math.hypot(q[0] - a[0] - k * (c[0] - a[0]), q[1] - a[1] - k * (c[1] - a[1])) > 1000:
            return False
        return not inside or min(math.dist(q, a), math.dist(q, c)) > 1000

    removed = 0
    for group in by.values():
        for it in group:
            if it["locked"]:
                continue
            if any(u is not it and u["live"] and u["w"] >= it["w"] and on(it["a"], u) and on(it["c"], u) for u in group):
                board.Remove(it["t"])
                it["live"] = False
                removed += 1
    cuts = 0
    for group in by.values():
        i = 0
        while i < len(group):
            it = group[i]
            q = None
            if it["live"]:
                q = next((p for u in group if u is not it and u["live"] for p in (u["a"], u["c"]) if on(p, it, True)), None)
            if q is None:
                i += 1
                continue
            t = it["t"]
            new = pcbnew.PCB_TRACK(board)
            new.SetStart(VECTOR2I(int(q[0]), int(q[1]))); new.SetEnd(VECTOR2I(int(it["c"][0]), int(it["c"][1])))
            new.SetWidth(it["w"]); new.SetLayer(t.GetLayer()); new.SetNet(t.GetNet()); new.SetLocked(it["locked"])
            board.Add(new)
            t.SetEnd(VECTOR2I(int(q[0]), int(q[1])))
            group.append(dict(t=new, key=it["key"], a=q, c=it["c"], w=it["w"], locked=it["locked"], live=True))
            it["c"] = q
            cuts += 1                           # look at the same track again: it may need another cut
    print("junctions tidied: %d track(s) on top of another removed, %d cut(s) where a track ends on another" % (removed, cuts))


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
        tidy_junctions(board)
        pcbnew.SaveBoard(PCB, board)
        sys.stdout.flush()
        # The pours go on in a fresh process: KiCad crashes when it fills zones on a board
        # whose tracks were cut and taken off a moment ago.
        import subprocess
        subprocess.check_call([sys.executable, os.path.abspath(__file__), "pour"])
    elif cmd == "pour":
        add_ground_pour(board)
        pcbnew.SaveBoard(PCB, board)
        print("saved", PCB)


if __name__ == "__main__":
    main()
