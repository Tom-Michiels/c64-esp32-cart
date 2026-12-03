"""Placement drawing: where every part goes, both sides, with the names the
silkscreen has no room for.

  KiCad-python gen_placement.py dump    -> out/placement.json (from cart.kicad_pcb)
  python3 gen_placement.py draw         -> out/placement_top.png, out/placement_bottom.png,
                                           out/placement.pdf (needs matplotlib)

The bottom is drawn as you see it with the board turned over sideways:
mirrored left to right, fingers still towards you.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import netlist as N  # noqa: E402

DATA = os.path.join(HERE, "out", "placement.json")
# value -> colour, for the parts that only differ by value
COLOURS = [("100n", "#bfe3c0"), ("220R", "#f6d7a8"), ("1k", "#f3b6b0"), ("10k", "#b9d4f1"), ("100k", "#d9c6ee"),
           ("10u", "#8fd0c8"), ("1u", "#e8e29a"), ("100p", "#f0b9dc")]


def dump():
    import pcbnew
    board = pcbnew.LoadBoard(os.path.join(HERE, "cart.kicad_pcb"))
    mm = pcbnew.ToMM
    edge = board.GetBoardEdgesBoundingBox()
    x0, yb = mm(edge.GetLeft()), mm(edge.GetBottom())
    parts = []
    for f in board.GetFootprints():
        groups = {}
        for pad in f.Pads():
            num = pad.GetNumber()
            key = num.split("_")[0] if f.GetReference() == "A1" else ""      # the dev board: one box per socket row
            bb = pad.GetBoundingBox()
            box = [mm(bb.GetLeft()) - x0, yb - mm(bb.GetBottom()), mm(bb.GetRight()) - x0, yb - mm(bb.GetTop())]
            g = groups.setdefault(key, dict(box=box, pin1=None))
            g["box"] = [min(g["box"][0], box[0]), min(g["box"][1], box[1]), max(g["box"][2], box[2]), max(g["box"][3], box[3])]
            if num in ("1", "J1_1", "J3_1", "A"):
                c = bb.GetCenter()
                g["pin1"] = [mm(c.x) - x0, yb - mm(c.y)]
        for key, g in groups.items():
            parts.append(dict(ref=f.GetReference(), value=f.GetValue(), row=key, box=g["box"], pin1=g["pin1"],
                              side="B" if f.IsFlipped() else "F", hole=f.GetReference().startswith("H")))
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    json.dump(dict(w=N.BOARD_W, h=N.BOARD_H, r=N.CORNER_R, parts=parts), open(DATA, "w"))
    print("wrote", DATA, "-", len(parts), "outlines")


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Circle, Polygon, Rectangle

    d = json.load(open(DATA))
    W, H, R = d["w"], d["h"], d["r"]
    colour = dict(COLOURS)
    k = 0.135                                   # inches per millimetre: a 0603 part is big enough to carry its name

    def page(side):
        mirror = side == "B"
        fig = plt.figure(figsize=((W + 26) * k, (H + 10) * k))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(-3, W + 23); ax.set_ylim(-4, H + 6); ax.set_aspect("equal"); ax.axis("off")
        X = (lambda x: W - x) if mirror else (lambda x: x)
        import math
        arc = lambda cx, a0: [(cx + R * math.cos(math.radians(a0 + i * 9)), H - R + R * math.sin(math.radians(a0 + i * 9))) for i in range(11)]
        outline = [(0, 0), (W, 0)] + arc(W - R, 0) + arc(R, 90)        # square at the finger edge, round at the far end
        ax.add_patch(Polygon(outline, closed=True, fc="#f4f6f1", ec="#333333", lw=1.2))
        title = "Top side (component side, dev board)" if side == "F" else "Bottom side, seen from below (board turned over sideways)"
        ax.text(W / 2, H + 3.2, "%s rev %s  -  %s" % (N.NAME, N.REV, title), ha="center", va="center", fontsize=11, weight="bold")
        ax.text(W / 2, -2.2, "this edge goes into the C64", ha="center", va="center", fontsize=8, color="#555555")
        used = []
        for p in d["parts"]:
            x1, y1, x2, y2 = p["box"]
            xa, xb = sorted((X(x1), X(x2)))
            w, h = xb - xa, y2 - y1
            if p["hole"]:
                ax.add_patch(Circle(((xa + xb) / 2, (y1 + y2) / 2), 1.6, fc="white", ec="#333333", lw=1.0))
                continue
            if p["ref"] == "CN1":
                ax.add_patch(Rectangle((xa, y1), w, h, fc="#f1dc8a", ec="#8a7a2a", lw=0.6))
                ax.text((xa + xb) / 2, (y1 + y2) / 2, "edge fingers %s" % ("1 - 22" if side == "F" else "A - Z"), ha="center", va="center", fontsize=8)
                for label, x in ((("1", "22") if side == "F" else ("A", "Z"))[0], X(2.54)), ((("1", "22") if side == "F" else ("A", "Z"))[1], X(55.88)):
                    ax.text(x, y2 + 0.9, label, ha="center", va="center", fontsize=7)
                continue
            through = p["ref"] == "A1" or p["ref"].startswith(("RN", "J")) or p["value"].startswith("ATF")
            if p["side"] != side and not through:
                continue
            here = p["side"] == side            # through-hole parts sit on one side, their pins show on both
            fc = colour.get(p["value"], "#dddddd") if here else "none"
            ax.add_patch(Rectangle((xa, y1), w, h, fc=fc, ec="#333333", lw=0.7, ls="-" if here else (0, (3, 2))))
            if p["pin1"] and here:
                ax.add_patch(Circle((X(p["pin1"][0]), p["pin1"][1]), 0.32, fc="#c0392b", ec="none"))
            name = p["ref"] + ((" " + p["row"]) if p["row"] else "")
            small = min(w, h) < 1.3
            text = name if (small or p["value"] in colour) else "%s\n%s" % (name, p["value"])
            if not here:
                text = name + " (pins)"
            upright = h > w * 1.3
            size = 4.6 if small else (7.5 if min(w, h) > 5 else 6.0)
            ax.text((xa + xb) / 2, (y1 + y2) / 2, text, ha="center", va="center", fontsize=size, rotation=90 if upright else 0,
                    color="#111111" if here else "#777777", linespacing=1.1)
            if here and p["value"] in colour and p["value"] not in used:
                used.append(p["value"])
        # legend: the values behind the colours
        y = H - 2
        ax.text(W + 3, y + 2.6, "values", fontsize=8, weight="bold", va="center")
        for v, c in COLOURS:
            if v in used:
                ax.add_patch(Rectangle((W + 3, y - 0.8), 3.2, 1.6, fc=c, ec="#333333", lw=0.6))
                ax.text(W + 7.2, y, v, fontsize=8, va="center")
                y -= 2.6
        ax.add_patch(Circle((W + 4.6, y), 0.32, fc="#c0392b", ec="none"))
        ax.text(W + 7.2, y, "pin 1", fontsize=8, va="center")
        ax.text(W + 3, y - 3.0, "dashed: pins of a part\non the other side", fontsize=7, va="top", color="#555555")
        return fig

    out = os.path.join(HERE, "out")
    with PdfPages(os.path.join(out, "placement.pdf")) as pdf:
        for side, name in (("F", "placement_top.png"), ("B", "placement_bottom.png")):
            fig = page(side)
            fig.savefig(os.path.join(out, name), dpi=150)
            pdf.savefig(fig)
            plt.close(fig)
    print("wrote out/placement_top.png, out/placement_bottom.png, out/placement.pdf")


if __name__ == "__main__":
    if sys.argv[1:] == ["dump"]:
        dump()
    elif sys.argv[1:] == ["draw"]:
        draw()
    else:
        raise SystemExit(__doc__)
