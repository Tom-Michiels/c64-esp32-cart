"""Product pictures of the case and of the board, rendered with Blender Cycles.

    Blender -b -P blender_scene.py -- [draft|final] [shot ...]

Shots: hero, rear, top, side, detail (in the case) and board, board_top,
board_bottom (the bare assembled board: dev board and logic chips plugged in).

The shapes are not made here: the case comes from SolidCraft
(build/blender/case.glb) and the board, with its tracks, solder mask and
print, from KiCad (build/blender/board.glb); render.sh exports both. This
script adds what neither has (the ESP32 dev board, the two logic chips, the
two large memories under the board), gives everything a material, lights it
and renders.

Two things in the pictures are finishing steps, not part of the print: the
engraving is filled with paint, and the resin is polished clear.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_case as G  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUALITY = args[0] if args else "draft"
MM = 0.001
SMOKE = (0.44, 0.38, 0.33)        # share of red, green and blue light that gets through one 2.2 mm wall


def v(x, y, z):
    return Vector((x * MM, y * MM, z * MM))


# ------------------------------------------------------------------ materials
def principled(name, color, metallic=0.0, roughness=0.5, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    for k, val in inputs.items():
        b.inputs[k.replace("_", " ")].default_value = val
    return m


def resin(name, transmission_per_wall, roughness=0.03, wall=G.WALL):
    """Tinted clear resin: light is lost with the distance it travels inside, so thick places are darker."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.5
    b.inputs["Roughness"].default_value = roughness
    bevel = nt.nodes.new("ShaderNodeBevel")            # no printed edge is knife-sharp
    bevel.samples = 4
    bevel.inputs["Radius"].default_value = 0.15 * MM
    nt.links.new(bevel.outputs["Normal"], b.inputs["Normal"])
    # light on its way to a lamp goes straight through (tinted by the volume), instead of being
    # treated as a caustic: that is what keeps the inside of the case free of noise
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(b.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    sigma = [-math.log(t) / (wall * MM) for t in transmission_per_wall]
    density = max(sigma) * 1.05
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (*[1 - s / density for s in sigma], 1)
    vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m


def solder_mask(name):
    """Green lacquer you can see the copper through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.10, 0.52, 0.20, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.18
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.10
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


M = {}
MADE = []           # every object made here, in order
PARTS = {}          # "case", "plugged" (dev board, logic chips), "board": lists of objects; "rig", "backdrop"; heights


def materials():
    M["resin"] = resin("Smoked resin", SMOKE)
    M["frost"] = resin("Smoked resin, satin", SMOKE, roughness=0.28)
    M["bumper"] = resin("Clear rubber", (0.93, 0.94, 0.95), roughness=0.12)
    M["white"] = principled("Paint white", (0.86, 0.85, 0.80), roughness=0.45)
    for n, c in (("red", (0.55, 0.02, 0.02)), ("orange", (0.80, 0.22, 0.01)), ("yellow", (0.85, 0.58, 0.02)), ("blue", (0.02, 0.16, 0.55))):
        M[n] = principled("Paint " + n, c, roughness=0.4)
    M["steel"] = principled("Black steel", (0.03, 0.03, 0.035), metallic=1.0, roughness=0.38)
    M["gold"] = principled("Gold", (1.0, 0.72, 0.30), metallic=1.0, roughness=0.22)
    M["tin"] = principled("Tin", (0.82, 0.83, 0.84), metallic=1.0, roughness=0.28)
    M["can"] = principled("Shield can", (0.80, 0.80, 0.78), metallic=1.0, roughness=0.34)
    M["usb"] = principled("USB shell", (0.62, 0.62, 0.60), metallic=1.0, roughness=0.36)
    M["copper"] = principled("Copper", (0.95, 0.60, 0.42), metallic=1.0, roughness=0.3)
    M["fr4"] = principled("FR4", (0.28, 0.26, 0.10), roughness=0.6)
    M["mask"] = solder_mask("Solder mask")
    M["silk"] = principled("Silkscreen", (0.90, 0.90, 0.86), roughness=0.6)
    M["epoxy"] = principled("Chip epoxy", (0.022, 0.022, 0.024), roughness=0.42)
    M["plastic"] = principled("Black plastic", (0.016, 0.016, 0.018), roughness=0.3)
    M["devpcb"] = principled("Black board", (0.012, 0.013, 0.016), roughness=0.22, Coat_Weight=0.6, Coat_Roughness=0.1)
    M["mark"] = principled("Laser marking", (0.42, 0.42, 0.40), roughness=0.6)
    M["cream"] = principled("Cream plastic", (0.78, 0.74, 0.62), roughness=0.4)
    M["backdrop"] = principled("Backdrop", (0.20, 0.20, 0.21), roughness=0.55)


# ------------------------------------------------------------------ small parts made here
def block(name, x0, y0, z0, x1, y1, z1, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.scale = ((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM)
    o.location = v((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    me.materials.append(mat)
    if bevel:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel * MM
        mod.segments = 3
    MADE.append(o)
    return o


def label(text, x, y, z, size, mat, rot=0.0, align="CENTER", face_down=False):
    cu = bpy.data.curves.new(text, "FONT")
    cu.body = text
    cu.size = size * MM
    cu.align_x = align
    cu.align_y = "CENTER"
    o = bpy.data.objects.new("Text " + text, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = v(x, y, z)
    o.rotation_euler = (0, math.pi if face_down else 0, rot)
    cu.materials.append(mat)
    MADE.append(o)
    return o


def usb_c(xc, y_back, y_mouth, z_board):
    """A USB-C socket: a thin steel shell with round ends, open towards +y, and the tongue
    with its contacts inside. 8.94 x 3.16 mm outside, the opening 8.34 x 2.56 mm."""
    def stadium(w, h, n=14):
        r = h / 2
        pts = [(w / 2 - r + r * math.cos(-math.pi / 2 + math.pi * k / n), r * math.sin(-math.pi / 2 + math.pi * k / n)) for k in range(n + 1)]
        pts += [(-w / 2 + r + r * math.cos(math.pi / 2 + math.pi * k / n), r * math.sin(math.pi / 2 + math.pi * k / n)) for k in range(n + 1)]
        return pts

    zc = z_board + 1.58
    outer, inner = stadium(8.94, 3.16), stadium(8.34, 2.56)
    me = bpy.data.meshes.new("UsbShell")
    bm = bmesh.new()
    ring = lambda prof, y: [bm.verts.new(((xc + px) * MM, y * MM, (zc + pz) * MM)) for px, pz in prof]
    n = len(outer)
    # each surface gets its own corners, so that the rim stays a crisp edge
    for prof, flip in ((outer, False), (inner, True)):               # outside and inside of the tube
        a, b = ring(prof, y_back), ring(prof, y_mouth)
        for k in range(n):
            q = (a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])
            bm.faces.new(q[::-1] if flip else q).smooth = True
    a, b = ring(outer, y_mouth), ring(inner, y_mouth)                # the rim of the mouth
    for k in range(n):
        bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(ring(outer, y_back)[::-1])                          # closed at the back
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("UsbShell", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(M["usb"])
    MADE.append(o)
    block("UsbBack", xc - 3.8, y_back + 0.3, zc - 1.1, xc + 3.8, y_mouth - 5.6, zc + 1.1, M["plastic"])
    block("UsbTongue", xc - 3.35, y_mouth - 5.7, zc - 0.35, xc + 3.35, y_mouth - 1.3, zc + 0.35, M["plastic"], 0.1)
    for k in range(12):                                              # contacts on top of the tongue
        x = xc + (k - 5.5) * 0.5
        block("UsbContact", x - 0.13, y_mouth - 4.9, zc + 0.35, x + 0.13, y_mouth - 1.6, zc + 0.38, M["gold"])
    for sx in (-1, 1):                                               # the shell's four legs, soldered into the board
        for y in (y_back + 1.2, y_mouth - 1.6):
            block("UsbLeg", xc + sx * 4.45 - 0.2, y - 0.5, z_board - 0.1, xc + sx * 4.45 + 0.2, y + 0.5, z_board + 1.3, M["usb"])


def dev_board():
    """The ESP32-S3 dev board on its two pin sockets, from the seller's drawing."""
    N = G.N
    j1x = N.PLACE["A1"][0]
    j3x = j1x - N.DEVKIT_ROW
    y1 = N.PLACE["A1"][1]
    ya, yb = y1 - N.DEVKIT_END, y1 + 21 * 2.54 + N.DEVKIT_END
    xm = (j1x + j3x) / 2
    xa, xb = xm - N.DEVKIT_W / 2, xm + N.DEVKIT_W / 2
    zs, zh, zt = G.SOCKET_H, G.SOCKET_H + G.HEADER_H, G.DEV_PCB_TOP
    for x in (j1x, j3x):
        block("Socket", x - 1.27, y1 - 1.27, 0, x + 1.27, y1 + 21 * 2.54 + 1.27, zs, M["plastic"], 0.15)
        block("Header", x - 1.27, y1 - 1.27, zs + 0.05, x + 1.27, y1 + 21 * 2.54 + 1.27, zh, M["plastic"], 0.15)
        for i in range(22):
            y = y1 + 2.54 * i
            block("Pin", x - 0.32, y - 0.32, zs - 3.0, x + 0.32, y + 0.32, zt + 1.2, M["gold"])
            block("Pad", x - 0.85, y - 0.85, zt, x + 0.85, y + 0.85, zt + 0.03, M["gold"])
    block("DevPcb", xa, ya, zh, xb, yb, zt, M["devpcb"], 0.1)
    # the module: its own small board that carries the antenna and sticks out, and the shield can
    my0 = ya - N.DEVKIT_ANT
    block("ModulePcb", xm - 9, my0, zt, xm + 9, my0 + 25.5, zt + 0.8, M["devpcb"], 0.05)
    block("ModuleCan", xm - 7.9, my0 + 6.6, zt + 0.8, xm + 7.9, my0 + 24.6, zt + 3.1, M["can"], 0.3)
    label("ESP32-S3-WROOM-1", xm, my0 + 17.5, zt + 3.11, 1.5, M["mark"], math.pi)
    label("N16R8", xm, my0 + 14.6, zt + 3.11, 1.3, M["mark"], math.pi)
    za = zt + 0.8
    for k in range(5):                                   # the printed antenna: a meander of gold track
        y = my0 + 1.0 + k * 1.05
        block("Antenna", xm - 7.6, y, za, xm + 7.6, y + 0.45, za + 0.03, M["gold"])
        xe = xm + 7.15 if k % 2 == 0 else xm - 7.6
        if k < 4:
            block("Antenna", xe, y, za, xe + 0.45, y + 1.5, za + 0.03, M["gold"])
    for i, ux in enumerate(G.USB_X):                     # two USB-C sockets
        usb_c(ux, yb - 6.9, yb + 0.4, zt)
    bx = xb - 19.1                                       # BOOT and RST, the LED and the chips, roughly where the drawing has them
    for name, d in (("BOOT", 28.0), ("RST", 33.2)):
        y = yb - d
        block("Tact", bx - 2.0, y - 1.5, zt, bx + 2.0, y + 1.5, zt + 1.4, M["tin"], 0.2)
        block("TactTop", bx - 0.9, y - 0.7, zt + 1.4, bx + 0.9, y + 0.7, zt + 1.9, M["plastic"], 0.1)
    block("Led", xa + 6.0, yb - 19.5, zt, xa + 9.5, yb - 16.0, zt + 1.2, M["cream"], 0.2)
    block("Uart", xa + 7.5, yb - 15.0, zt, xa + 11.5, yb - 11.0, zt + 0.85, M["epoxy"], 0.1)
    block("Regulator", xb - 12.0, yb - 22.0, zt, xb - 5.5, yb - 18.5, zt + 1.6, M["epoxy"], 0.15)
    block("RegulatorTab", xb - 10.5, yb - 23.6, zt, xb - 7.0, yb - 22.0, zt + 0.5, M["tin"])
    for k in range(7):
        block("Passive", xb - 8.0 + (k % 2) * 2.2, yb - 16.5 + k * 1.3, zt, xb - 6.4 + (k % 2) * 2.2, yb - 15.7 + k * 1.3, zt + 0.5, M["cream" if k % 3 else "epoxy"])


def logic_chips(board_objects):
    """The two ATF22V10 in their sockets (KiCad's model shows the empty sockets)."""
    for o in board_objects:
        if o.name.split(".")[0] in ("U21", "U22"):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            x0, x1 = min(p.x for p in bb) / MM, max(p.x for p in bb) / MM
            y0, y1 = min(p.y for p in bb) / MM, max(p.y for p in bb) / MM
            z = max(p.z for p in bb) / MM
            xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
            block("Dip", xc - 3.3, y0 + 0.4, z + 0.5, xc + 3.3, y1 - 0.4, z + 3.8, M["epoxy"], 0.25)
            for i in range(12):
                y = y0 + 1.27 + 2.54 * i + 0.0
                for sx in (-1, 1):
                    block("Leg", xc + sx * 3.3 - 0.15, y - 0.25, z + 1.9, xc + sx * 3.81 + 0.15 * sx, y + 0.25, z + 2.2, M["tin"])
                    block("Leg", xc + sx * 3.81 - 0.15, y - 0.25, z - 0.5, xc + sx * 3.81 + 0.15, y + 0.25, z + 2.2, M["tin"])
            label("ATF22V10C", xc - 0.9, yc, z + 3.81, 1.9, M["mark"], math.pi / 2)
            label("10PU", xc + 1.4, yc, z + 3.81, 1.5, M["mark"], math.pi / 2)


def memories():
    """The two 512 KB memories under the board: KiCad has no 3D model for their SOP-32 package."""
    zb = -1.55                                           # the board's bottom face
    for ref in ("U17", "U18"):
        x, y, rot, side = G.N.PLACE[ref]
        block("Sop", x - 10.25, y - 5.65, zb - 2.8, x + 10.25, y + 5.65, zb - 0.2, M["epoxy"], 0.25)
        for i in range(16):
            lx = x + (i - 7.5) * 1.27
            for sy in (-1, 1):
                ya, yb = sorted((y + sy * 5.6, y + sy * 6.2))
                block("Leg", lx - 0.2, ya, zb - 1.6, lx + 0.2, yb, zb - 1.35, M["tin"])
                ya, yb = sorted((y + sy * 6.0, y + sy * 6.2))
                block("Leg", lx - 0.2, ya, zb - 1.6, lx + 0.2, yb, zb - 0.05, M["tin"])
                ya, yb = sorted((y + sy * 6.0, y + sy * 7.05))
                block("Leg", lx - 0.2, ya, zb - 0.25, lx + 0.2, yb, zb - 0.03, M["tin"])
        label("AS6C4008-55SIN", x, y + 1.3, zb - 2.81, 1.8, M["mark"], 0.0, face_down=True)
        label("ALLIANCE", x, y - 1.6, zb - 2.81, 1.4, M["mark"], 0.0, face_down=True)


# ------------------------------------------------------------------ imported parts
def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def set_material(o, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)


def paint_engraving(top):
    """Fill the engraved letters and stripes with paint, and give the label field a satin floor."""
    me = top.data
    names = ["resin", "frost", "white", "red", "orange", "yellow", "blue"]
    me.materials.clear()
    for n in names:
        me.materials.append(M[n])
    idx = {n: i for i, n in enumerate(names)}
    lx0, ly0, lx1, ly1 = G.LABEL
    z_label = G.Z_TOP - G.LABEL_D
    z_art = z_label - G.TEXT_D
    z_num = G.Z_TOP - G.TEXT_D
    stripes, y = [], ly1 - 16.0
    for t, colour in zip((2.2, 1.6, 1.1, 0.7), ("red", "orange", "yellow", "blue")):
        stripes.append((y - t, y, colour))
        y -= t + 1.0
    mw = top.matrix_world
    for p in me.polygons:
        if (mw.to_3x3() @ p.normal).normalized().z < 0.9:
            continue
        c = mw @ p.center
        x, yy, z = c.x / MM, c.y / MM, c.z / MM
        inside = lx0 < x < lx1 and ly0 < yy < ly1
        if inside and abs(z - z_art) < 0.03:
            colour = "white"
            for a, b, col in stripes:
                if a - 0.05 < yy < b + 0.05:
                    colour = col
            p.material_index = idx[colour]
        elif inside and abs(z - z_label) < 0.03:
            p.material_index = idx["frost"]
        elif abs(z - z_num) < 0.03 and yy < ly0 and yy > G.BUTTONS[0][1] + 3.0:
            p.material_index = idx["white"]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    case = import_glb(os.path.join(HERE, "build", "blender", "case.glb"))
    keep = {"Top", "Bottom", "Cap1", "Cap2", "Cap3"} | {"Bumper%d" % i for i in range(1, 5)} | {"Screw%d" % i for i in range(1, 5)}
    bpy.context.view_layer.update()
    for o in case:                                       # free the parts from the file's own grouping before that goes
        if o.name in keep:
            world = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = world
    bpy.context.view_layer.update()
    PARTS["case"] = [o for o in case if o.name in keep]
    for o in case:
        if o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith("Bumper"):
            set_material(o, M["bumper"])
            o.location.z -= 0.02 * MM                    # glass bodies must not share a face
        elif o.name.startswith("Screw"):
            set_material(o, M["steel"])
        elif o.name == "Bottom":
            set_material(o, M["resin"])
            o.location.z -= 0.02 * MM
        elif o.name == "Top":
            paint_engraving(o)
        else:
            set_material(o, M["resin"])
    board = import_glb(os.path.join(HERE, "build", "blender", "board.glb"))
    for o in board:
        if o.parent is None:                             # KiCad: sheet coordinates, z = 0 on the bottom of the board
            o.location += Vector((-0.1, 0.14, -0.00151))
    bpy.context.view_layer.update()
    swap = {"mat_13": "copper", "mat_14": "gold", "mat_15": "silk", "mat_16": "mask", "mat_17": "fr4"}
    for o in board:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            base = slot.material.name.split(".")[0]
            if base in swap and o.name.startswith("=>"):
                slot.material = M[swap[base]]
            else:
                b = slot.material.node_tree.nodes.get("Principled BSDF")
                col = b.inputs["Base Color"].default_value
                if max(col[:3]) - min(col[:3]) < 0.12 and col[0] > 0.3:      # grey: leads and pins
                    b.inputs["Metallic"].default_value = 1.0
                    b.inputs["Roughness"].default_value = 0.3
                else:
                    b.inputs["Roughness"].default_value = 0.45
    meshes = [o for o in board if o.type == "MESH"]
    PARTS["board"] = meshes
    zs = [(o.matrix_world @ Vector(c)).z / MM for o in meshes for c in o.bound_box]
    PARTS["top_z"] = max(zs)                             # tallest part on the top side, without the dev board
    n = len(MADE)
    memories()
    PARTS["bottom_z"] = min(zs + [(o.matrix_world @ Vector(c)).z / MM for o in MADE[n:] if o.type == "MESH" for c in o.bound_box])
    n = len(MADE)
    logic_chips(meshes)
    dev_board()
    PARTS["plugged"] = MADE[n:]
    # everything hangs on one handle, so that a shot can turn the board over
    rig = bpy.data.objects.new("Rig", None)
    bpy.context.scene.collection.objects.link(rig)
    for o in list(bpy.data.objects):
        if o.parent is None and o is not rig:
            o.parent = rig
    PARTS["rig"] = rig
    backdrop()


def backdrop():
    """A seamless studio sweep: a floor that curves up into a wall all round."""
    z0 = G.Z_DESK * MM
    me = bpy.data.meshes.new("Backdrop")
    bm = bmesh.new()
    prof = [(0.0, z0), (0.55, z0)] + [(0.55 + 0.35 * math.sin(a), z0 + 0.35 * (1 - math.cos(a))) for a in [math.pi / 2 * k / 16 for k in range(1, 17)]] + [(0.9, z0 + 1.6)]
    steps = 128
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * s / steps), r * math.sin(2 * math.pi * s / steps), z)) for r, z in prof[1:]] for s in range(steps)]
    centre = bm.verts.new((0, 0, z0))
    for s in range(steps):
        a, b = rings[s], rings[(s + 1) % steps]
        bm.faces.new((centre, a[0], b[0]))
        for k in range(len(a) - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Backdrop", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = v(G.XM, 57.0, 0)
    me.materials.append(M["backdrop"])
    PARTS["backdrop"] = o


# ------------------------------------------------------------------ light and camera
def spherical(target, dist, az, el):
    az, el = math.radians(az), math.radians(el)
    return target + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist


def aim(o, target):
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()


def lamp(name, target, dist, az, el, w, h, watts, colour=(1, 1, 1)):
    li = bpy.data.lights.new(name, "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y = w, h
    li.energy = watts
    li.color = colour
    o = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(o)
    o.location = spherical(target, dist, az, el)
    aim(o, target)
    return o


SHOTS = {      # az: 0 looks from the C64's side, 90 from the right; el: degrees above the desk; d: metres
    "hero":   dict(az=32, el=33, d=0.37, lens=85, target=(G.XM, 55, 2), focus=(G.XM, 40, 12)),
    "rear":   dict(az=148, el=27, d=0.37, lens=85, target=(G.XM, 60, 2), focus=(G.XM, 90, 12)),
    "top":    dict(az=0, el=89, d=0.42, lens=85, target=(G.XM, 57, 0), focus=(G.XM, 57, 21)),
    "side":   dict(az=90, el=7, d=0.38, lens=85, target=(G.XM, 57, 2), focus=(G.X1, 57, 5)),
    "detail": dict(az=18, el=38, d=0.22, lens=85, target=(26, 40, 14), focus=(26, 40, 21)),
    # the assembled board without the case; "flip" turns it over sideways, bottom up
    "board":        dict(az=32, el=36, d=0.31, lens=85, target=(G.XM, 47, 3), focus=(G.XM, 38, 8), case=False),
    "usb":          dict(az=152, el=24, d=0.16, lens=85, target=(G.XM - 11, 92, 14), focus=(G.XM - 11, 93, 14), case=False),
    "board_top":    dict(az=0, el=89, d=0.275, lens=85, target=(G.XM, 50, 0), focus=(G.XM, 50, 2), case=False, portrait=True),
    "board_bottom": dict(az=0, el=89, d=0.275, lens=85, target=(G.XM, 50, 0), focus=(G.XM, 50, 2), case=False, portrait=True,
                         flip=True, plugged=False),
}


def stage(shot):
    s = SHOTS[shot]
    scene = bpy.context.scene
    for o in [o for o in scene.objects if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(o, do_unlink=True)
    in_case, plugged, flip = s.get("case", True), s.get("plugged", True), s.get("flip", False)
    for o in PARTS["case"]:
        o.hide_render = not in_case
    for o in PARTS["plugged"]:
        o.hide_render = not plugged
    rig = PARTS["rig"]
    rig.rotation_euler = (0, math.pi if flip else 0, 0)
    rig.location = v(2 * G.XM if flip else 0, 0, 0)
    # the desk: under the rubber feet, or right under whatever the bare board lies on
    floor = G.Z_DESK if in_case else (-PARTS["top_z"] if flip else PARTS["bottom_z"])
    PARTS["backdrop"].location.z = (floor - G.Z_DESK - 0.02) * MM
    w, h = (720, 480) if QUALITY == "draft" else (2000, 1334)
    scene.render.resolution_x, scene.render.resolution_y = (h, w) if s.get("portrait") else (w, h)
    centre = v(G.XM, 57, 5)
    az = s["az"]
    # the lamps turn with the camera, so every view is lit the same way
    if s["el"] > 80:
        # straight from above: every lamp low, or the glossy board mirrors it into the lens
        lamp("Key", centre, 0.55, az - 55, 33, 0.45, 0.45, 11)
        lamp("Fill", centre, 0.60, az + 65, 22, 0.50, 0.40, 4.0, (1.0, 0.96, 0.92))
        lamp("Rim", centre, 0.60, az + 150, 30, 0.12, 0.70, 7, (0.95, 0.97, 1.0))
        lamp("Kick", centre, 0.55, az - 140, 20, 0.10, 0.50, 3)
    else:
        lamp("Key", centre, 0.55, az - 55, 52, 0.45, 0.45, 7)
        lamp("Fill", centre, 0.60, az + 65, 22, 0.50, 0.40, 1.8, (1.0, 0.96, 0.92))
        lamp("Rim", centre, 0.60, az + 150, 48, 0.12, 0.70, 8, (0.95, 0.97, 1.0))
        lamp("Kick", centre, 0.55, az - 140, 20, 0.10, 0.50, 3)
        lamp("Top", centre, 0.55, az + 90, 68, 0.35, 0.35, 1.6)
    cam = bpy.data.cameras.new("Camera")
    cam.lens = s["lens"]
    cam.sensor_width = 36
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 16 if shot != "detail" else 32
    o = bpy.data.objects.new("Camera", cam)
    scene.collection.objects.link(o)
    target = v(*s["target"])
    o.location = spherical(target, s["d"], az, s["el"])
    aim(o, target)
    cam.dof.focus_distance = (v(*s["focus"]) - o.location).length
    cam.clip_start = 0.01
    scene.camera = o


def settings():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    c = scene.cycles
    c.device = "GPU"
    samples, w, h = (96, 720, 480) if QUALITY == "draft" else (640, 2000, 1334)
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02 if QUALITY == "draft" else 0.008
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 40
    c.transmission_bounces = 32
    c.glossy_bounces = 12
    c.diffuse_bounces = 4
    c.transparent_max_bounces = 40
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 0.6
    c.sample_clamp_indirect = 8.0
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.03, 0.03, 0.035, 1)
    scene.world = world
    scene.render.image_settings.file_format = "PNG"


def main():
    build()
    settings()
    out = os.path.join(HERE, "renders")
    os.makedirs(out, exist_ok=True)
    for shot in (args[1:] or list(SHOTS)):
        stage(shot)
        bpy.context.scene.render.filepath = os.path.join(out, shot + ("" if QUALITY == "final" else "_draft") + ".png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", shot, flush=True)


main()
