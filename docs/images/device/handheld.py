"""A Brick Pro-style handheld in Blender, with a UI picture on its screen.

blender -b -P handheld.py -- <screen.png> <out.png> <view> <color> [width height]

view: hero (three-quarter, standing), front (straight on), desk (lying on a desk, from above).
color: black or white. SAMPLES=<n> in the environment: Cycles samples (default 128).

Proportions follow product photos of the TrimUI Brick Pro (84 x 126 mm, measured at 0.1 mm per
pixel off a front view): the black glass across the top half, the D-pad and four face buttons
under it with two lit pills between them, two sticks with light rings, three small buttons and
two speaker grilles at the bottom, side buttons, a slider and a power button, and a ribbed grip
on the back with the shoulder buttons on it. The maker's names and logos are left out.
One Blender unit is a millimetre (the lights are strong to match).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SCREEN, OUT, VIEW, COLOR = argv[0], argv[1], argv[2], argv[3]
RES = (int(argv[4]), int(argv[5])) if len(argv) > 5 else (1600, 1200)

W, H = 84.0, 126.3  # the body's outline
T = 11.0  # the front slab's thickness: its face at z = T / 2
FZ = T / 2

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, color, rough=0.5, coat=0.0, emit=None, strength=1.0, image=None, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    if image:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(image)
        tex.interpolation = "Cubic"
        nt.links.new(tex.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Base Color"].default_value = (0, 0, 0, 1)
        p.inputs["Emission Strength"].default_value = strength
    elif emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = strength
    return m


if COLOR == "white":
    shell = mat("shell", (0.70, 0.69, 0.66), rough=0.55)
    keys = mat("keys", (0.30, 0.30, 0.31), rough=0.45)
    ink = mat("ink", (0.12, 0.12, 0.12), rough=0.6)
    bg = (0.86, 0.86, 0.85)
else:
    shell = mat("shell", (0.028, 0.028, 0.030), rough=0.5)
    keys = mat("keys", (0.016, 0.016, 0.017), rough=0.42, coat=0.2)
    ink = mat("ink", (0.10, 0.10, 0.10), rough=0.6)
    bg = (0.80, 0.80, 0.80)
glass = mat("glass", (0.002, 0.002, 0.002), rough=0.08, coat=0.35, spec=0.25)
holes = mat("holes", (0.004, 0.004, 0.004), rough=0.9)
glow = mat("glow", (1, 1, 1), emit=(1.0, 0.98, 0.95), strength=6.0)
pill = mat("pill", (1, 1, 1), emit=(1.0, 1.0, 1.0), strength=2.5)
green = mat("green", (0.25, 0.68, 0.52), rough=0.4)
screen = mat("screen", (0, 0, 0), image=SCREEN, strength=1.5)

device = []


def keep(o, material=None, smooth=True):
    if material:
        o.data.materials.append(material)
    if smooth and o.type == "MESH":
        for f in o.data.polygons:
            f.use_smooth = True
    device.append(o)
    return o


def bevel(o, width, segments=4, angle=30):
    b = o.modifiers.new("bevel", "BEVEL")
    b.width = width
    b.segments = segments
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle)
    w = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    return o


def outline(w, h, r_top, r_bottom, steps=12):
    """A rectangle's outline (centred) with its own corner radius at the top and the bottom."""
    pts = []
    corners = [((w / 2 - r_top, h / 2 - r_top), r_top, 0), ((-w / 2 + r_top, h / 2 - r_top), r_top, 90),
               ((-w / 2 + r_bottom, -h / 2 + r_bottom), r_bottom, 180), ((w / 2 - r_bottom, -h / 2 + r_bottom), r_bottom, 270)]
    for (cx, cy), r, a0 in corners:
        for i in range(steps + 1):
            a = math.radians(a0 + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def slab(name, pts, z0, z1, material, edge=0.8, at=(0, 0)):
    """An extruded outline from z0 to z1, its edges rounded by `edge`."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x + at[0], y + at[1], z0)) for x, y in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    if edge:
        bevel(o, edge, segments=5, angle=40)
    return keep(o, material)


def box(name, size, loc, radius, material, segments=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bevel(o, radius, segments, angle=50)
    return keep(o, material)


def disc(name, r, depth, loc, material, edge=0.5, verts=64, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, vertices=verts)
    o = bpy.context.object
    o.name = name
    if rot:
        o.rotation_euler = rot
    if edge:
        bevel(o, edge, 4, angle=50)
    return keep(o, material)


def ring(name, r0, r1, depth, loc, material):
    bpy.ops.mesh.primitive_cylinder_add(radius=r1, depth=depth, location=loc, vertices=96)
    o = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(radius=r0, depth=depth * 3, location=loc, vertices=96)
    cut = bpy.context.object
    b = o.modifiers.new("cut", "BOOLEAN")
    b.object = cut
    b.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(cut)
    o.name = name
    return keep(o, material)


def label(text, loc, size, material):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.object
    t.data.body = text
    t.data.size = size
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.extrude = 0.04
    return keep(t, material, smooth=False)


# ---- the body ----
slab("body", outline(W, H, 1.2, 5.5), -T / 2, T / 2, shell, edge=0.9)
# the back's grip: a raised block over the lower half, narrower than the body, with ribs
GY0, GY1 = -H / 2 + 1.5, -2.0
gw = W - 9.0
slab("grip", outline(gw, GY1 - GY0, 2.5, 5.0), -T / 2 - 8.0, -T / 2 + 0.2, shell, edge=1.6, at=(0, (GY0 + GY1) / 2))
for i in range(14):
    y = GY0 + 12 + i * 3.0
    if y > GY1 - 6:
        break
    box(f"rib-{i}", (gw - 14, 1.0, 0.6), (0, y, -T / 2 - 8.1), 0.25, shell)
# the shoulder buttons on top of the grip: L2/R2 at the back, L1/R1 in front of them
for x in (-gw / 2 + 11, gw / 2 - 11):
    box(f"shoulder-2-{x}", (17, 5.0, 4.0), (x, GY1 + 1.0, -T / 2 - 6.0), 1.2, keys)
    box(f"shoulder-1-{x}", (17, 5.0, 3.6), (x, GY1 + 1.0, -T / 2 - 2.0), 1.2, keys)

# ---- the front ----
# the glass over the top half (82 x 64.6 mm), the panel under it (80 x 60, 4:3)
gy0, gy1 = -1.45, H / 2 - 1.0
box("glass", (82.0, gy1 - gy0, 0.7), (0, (gy0 + gy1) / 2, FZ + 0.05), 0.35, glass)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, (gy0 + gy1) / 2 + 0.3, FZ + 0.42))
p = bpy.context.object
p.name = "screen"
p.scale = (80.0, 60.0, 1)
keep(p, screen, smooth=False)
# the D-pad
dx, dy = -25.2, -15.95
a, b = 9.75, 3.2
cross = [(b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b), (-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b)]
slab("dpad", cross, FZ - 0.3, FZ + 1.9, keys, edge=0.7, at=(dx, dy))
# the two lit pills between the pads
for x in (-6.1, 6.1):
    box(f"pill-{x}", (8.0, 2.7, 0.9), (x, -7.85, FZ + 0.2), 1.3, pill)
# the face buttons: X top, Y left, A right, B bottom
fx, fy, off = 25.0, -15.95, 7.3
for name, ox, oy in (("X", 0, off), ("Y", -off, 0), ("A", off, 0), ("B", 0, -off)):
    disc("key-" + name, 3.5, 2.6, (fx + ox, fy + oy, FZ + 0.9), keys, edge=0.9)
    label(name, (fx + ox, fy + oy, FZ + 2.22), 3.0, ink)
# the sticks: a lit ring in the face, a cap on a short stem
for x in (-17.5, 17.5):
    ring(f"stick-ring-{x}", 6.9, 7.6, 0.6, (x, -38.65, FZ + 0.05), glow)
    disc(f"stick-well-{x}", 6.9, 0.5, (x, -38.65, FZ - 0.1), holes, edge=0.1)
    disc(f"stick-stem-{x}", 3.2, 3.0, (x, -38.65, FZ + 1.4), keys, edge=0.3)
    disc(f"stick-cap-{x}", 6.6, 2.0, (x, -38.65, FZ + 3.4), keys, edge=0.8)
# three small round buttons, two speaker grilles
for x in (-9.8, 0.0, 9.7):
    disc(f"small-{x}", 2.4, 1.4, (x, -55.15, FZ + 0.4), keys, edge=0.45)
for sx in (-27.5, 27.5):
    for r in range(2):
        for c in range(7):
            disc(f"hole-{sx}-{r}-{c}", 0.38, 0.4, (sx + (c - 3) * 1.25 + r * 0.62, -54.4 - r * 1.1, FZ + 0.02), holes, edge=0.0, verts=12)

# ---- the sides ----
# left: three buttons; right: the slider, the power button, a slanted vent on the lower half
for y, l in ((46.3, 9.0), (34.3, 9.0), (13.6, 7.5)):
    box(f"side-l-{y}", (1.8, l, 4.0), (-W / 2 - 0.4, y, 0.5), 0.6, keys)
box("slider", (1.6, 7.0, 3.6), (W / 2 + 0.3, 42.3, 0.5), 0.5, keys)
for i in range(5):
    box(f"slider-rib-{i}", (0.5, 0.5, 3.2), (W / 2 + 1.1, 40.0 + i * 1.15, 0.5), 0.1, keys)
box("power", (1.8, 7.0, 3.6), (W / 2 + 0.4, 25.85, 0.5), 0.8, green)
for i in range(16):
    c = Vector((W / 2 + 0.05, -8.0 - i * 2.6, -0.5))
    v = box(f"vent-{i}", (0.5, 0.6, 6.0), c, 0.15, holes)
    # (box bakes its place into the mesh: tilt it about its own centre)
    v.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.radians(28), 4, "X") @ Matrix.Translation(-c))
# the bottom edge: the USB-C ports and the headphone socket
for x, w in ((-14.0, 9.0), (14.0, 9.0)):
    box(f"usb-{x}", (w, 1.2, 3.2), (x, -H / 2 + 0.3, 0.0), 1.4, holes)
disc("jack", 1.8, 1.2, (0.0, -H / 2 + 0.3, 0.0), holes, edge=0.0, rot=(math.radians(90), 0, 0))

# ---- the view ----
root = bpy.data.objects.new("root", None)
scene.collection.objects.link(root)
for o in device:
    o.parent = root

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (*bg, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

floor = mat("floor", bg, rough=0.9)


def backdrop(material, back=500.0, radius=400.0, width=6000.0):
    """A studio sweep: the floor curving up into a wall `back` mm behind the device."""
    prof = [(-4000.0, 0.0), (back - radius, 0.0)]
    for i in range(1, 17):
        a = math.radians(90 * i / 16)
        prof.append((back - radius + radius * math.sin(a), radius - radius * math.cos(a)))
    prof.append((back, 4000.0))
    me = bpy.data.meshes.new("backdrop")
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in (-width / 2, width / 2)]
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("backdrop", me)
    scene.collection.objects.link(o)
    for f in o.data.polygons:
        f.use_smooth = True
    o.data.materials.append(material)
    return o


def area(name, loc, power, size, color=(1, 1, 1), at=(0, 0, 0)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.name = name
    l.data.energy = power
    l.data.size = size
    l.data.color = color
    l.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return l


bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam
cam.data.lens = 85
cam.data.clip_start = 1
cam.data.clip_end = 20000
target = Vector((0, 0, 0))

if VIEW == "front":
    # straight at the face, the device standing on its bottom edge
    root.rotation_euler = (math.radians(90), 0, 0)
    root.location = (0, 0, H / 2)
    backdrop(floor)
    target = Vector((0, 0, H / 2))
    cam.location = (0, -620, H / 2 + 10)
    area("key", (-250, -400, 450), 4.0e6, 400, (1.0, 0.97, 0.94), at=target)
    area("fill", (300, -350, 150), 1.5e6, 400, (0.92, 0.95, 1.0), at=target)
    area("top", (0, 100, 600), 1.5e6, 500, at=target)
elif VIEW == "side":
    root.rotation_euler = (math.radians(90), 0, 0)
    root.location = (0, 0, H / 2)
    target = Vector((0, 0, H / 2))
    cam.location = (600, -60, H / 2)
    area("key", (400, -300, 400), 4.0e6, 400, at=target)
elif VIEW == "desk":
    # lying on a desk on its grip, seen from above and in front
    root.rotation_euler = (math.radians(-4), 0, math.radians(-12))
    root.location = (0, 0, T / 2 + 8.0 + 1.0)
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, 0))
    bpy.context.object.data.materials.append(mat("desk", (0.22, 0.2, 0.18), rough=0.75))
    target = Vector((0, -4, 8))
    cam.location = (60, -330, 520)
    area("key", (-300, 200, 500), 5.0e6, 450, (1.0, 0.95, 0.88), at=target)
    area("fill", (350, -250, 250), 1.2e6, 400, (0.85, 0.9, 1.0), at=target)
else:
    # standing, turned to show the right side, tipped back a little
    root.rotation_euler = (math.radians(80), 0, 0)
    root.location = (0, 0, H / 2 + 22)
    backdrop(floor)
    target = Vector((6, 0, H / 2 + 14))
    cam.location = (300, -520, 190)
    area("key", (-350, -300, 500), 5.0e6, 450, (1.0, 0.97, 0.94), at=target)
    area("fill", (420, -300, 220), 1.6e6, 420, (0.9, 0.94, 1.0), at=target)
    area("rim", (250, 400, 300), 3.0e6, 300, (0.9, 0.95, 1.0), at=target)

cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.dof.use_dof = VIEW != "front"
cam.data.dof.focus_distance = (target - cam.location).length
cam.data.dof.aperture_fstop = 0.35

scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.environ.get("SAMPLES", "128"))
scene.cycles.use_denoising = True
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
except Exception:
    pass
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("Rendered", OUT)
