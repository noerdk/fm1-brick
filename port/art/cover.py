# FM-1 for TrimUI Brick: the launcher's cover art (EmulationStation image/thumbnail) and marquee.
# blender -b -P cover.py -- <fonts dir> <out dir> [cover|marquee|both]   (SAMPLES=n, default 192)
# Original artwork: neon FM waveforms (a carrier phase-modulated by another sine) over a glossy
# grid, the title in Barlow Black Italic (SIL OFL 1.1) as beveled chrome.
# Fonts dir: Barlow-BlackItalic.ttf and Barlow-SemiBold.ttf from
# https://github.com/google/fonts/tree/main/ofl/barlow (not in git). The glow is a numpy pass
# after the render (cover-raw.png -> cover.png).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
FONTS, OUT = argv[0], argv[1]
WHAT = argv[2] if len(argv) > 2 else "both"
SAMPLES = int(os.environ.get("SAMPLES", "192"))
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        s.cycles.device = "GPU"
    except Exception:
        pass
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = True
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    return s


def mat(name, base=(0, 0, 0), metal=0.0, rough=0.5, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def neon(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def world(s, sky=True):
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # (Generated on the world: the view direction, z up from -1 to 1)
    r = ramp.color_ramp
    # (z of the view direction, -1..1: 0 is the horizon; below it the floor hides the sky)
    r.elements[0].position = 0.0
    r.elements[0].color = (0.75, 0.09, 0.40, 1)
    r.elements[1].position = 0.5
    r.elements[1].color = (0.001, 0.001, 0.004, 1)
    for p, c in [(0.03, (0.28, 0.04, 0.30, 1)), (0.10, (0.06, 0.015, 0.12, 1)), (0.22, (0.008, 0.005, 0.03, 1))]:
        e = r.elements.new(p)
        e.color = c
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    # stars: sparse bright points high in the sky
    noise = nt.nodes.new("ShaderNodeTexVoronoi")
    noise.inputs["Scale"].default_value = 260
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "LESS_THAN"
    st.inputs[1].default_value = 0.05
    nt.links.new(noise.outputs["Distance"], st.inputs[0])
    hi = nt.nodes.new("ShaderNodeMath")
    hi.operation = "GREATER_THAN"
    hi.inputs[1].default_value = 0.12
    nt.links.new(sep.outputs["Z"], hi.inputs[0])
    sm = nt.nodes.new("ShaderNodeMath")
    sm.operation = "MULTIPLY"
    nt.links.new(st.outputs[0], sm.inputs[0])
    nt.links.new(hi.outputs[0], sm.inputs[1])
    sm2 = nt.nodes.new("ShaderNodeMath")
    sm2.operation = "MULTIPLY"
    sm2.inputs[1].default_value = 3.0 if sky else 0.0
    nt.links.new(sm.outputs[0], sm2.inputs[0])
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs[0], add.inputs[6])
    nt.links.new(sm2.outputs[0], add.inputs[7])
    nt.links.new(add.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs[0])


def floor():
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 0))
    f = bpy.context.object
    m = bpy.data.materials.new("floor")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.004, 0.003, 0.008, 1)
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Specular IOR Level"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def line(axis, period):
        # 1 near a grid line along `axis`, else 0
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = period
        nt.links.new(sep.outputs[axis], d.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
        nt.links.new(d.outputs[0], fr.inputs[0])
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], sub.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        nt.links.new(sub.outputs[0], ab.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.485
        nt.links.new(ab.outputs[0], gt.inputs[0])
        return gt
    lx, ly = line("X", 2.5), line("Y", 2.5)
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(lx.outputs[0], mx.inputs[0]); nt.links.new(ly.outputs[0], mx.inputs[1])
    # fade with distance from the camera (object y: the plane's centre is 60 ahead)
    fy = nt.nodes.new("ShaderNodeMapRange")
    fy.inputs["From Min"].default_value = -62
    fy.inputs["From Max"].default_value = 30
    fy.inputs["To Min"].default_value = 1.0
    fy.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Y"], fy.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(mx.outputs[0], mul.inputs[0]); nt.links.new(fy.outputs[0], mul.inputs[1])
    s = nt.nodes.new("ShaderNodeMath"); s.operation = "MULTIPLY"; s.inputs[1].default_value = 2.6
    nt.links.new(mul.outputs[0], s.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.6, 1)
    nt.links.new(s.outputs[0], b.inputs["Emission Strength"])
    f.data.materials.append(m)


def wave(name, color, strength, y, z, amp, fc, fm, index, phase, width=0.055, span=34):
    pts = []
    n = 900
    for i in range(n):
        t = i / (n - 1)
        x = -span / 2 + span * t
        u = t * 2 * math.pi
        v = amp * math.sin(fc * u + phase + index * math.sin(fm * u))
        pts.append((x, y, z + v))
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = width
    cu.bevel_resolution = 4
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(neon(name, color, strength))
    return o


def text(body, font, size, loc, rot, ext, bevel, material, align="CENTER", spacing=1.0):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(os.path.join(FONTS, font))
    cu.size = size
    cu.extrude = ext
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.space_character = spacing
    o = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(material)
    return o


def area(loc, rot, energy, color, size):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    l = bpy.context.object.data
    l.energy = energy
    l.color = color
    l.size = size
    return l


def chrome():
    m = bpy.data.materials.new("chrome")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.1
    b.inputs["Emission Strength"].default_value = 1.1
    # a vertical gradient on the face: pale steel at the top to hot pink at the bottom
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    r = ramp.color_ramp
    r.elements[0].position = 0.15
    r.elements[0].color = (1.0, 0.08, 0.45, 1)
    r.elements[1].position = 0.95
    r.elements[1].color = (0.75, 0.97, 1.0, 1)
    e = r.elements.new(0.5)
    e.color = (0.55, 0.25, 1.0, 1)
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    nt.links.new(ramp.outputs[0], b.inputs["Emission Color"])
    return m


def camera(loc, target, lens):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 1000
    c = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(c)
    c.location = loc
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = c


def logo(z=3.0, SIZE=5.8):
    t = text("FM-1", "Barlow-BlackItalic.ttf", SIZE, (0, 0, z), (math.radians(90), 0, 0), 0.32, 0.05, chrome(), spacing=1.02)
    # a thin neon outline just behind the letters
    o = text("FM-1", "Barlow-BlackItalic.ttf", SIZE, (0, 0.42, z), (math.radians(90), 0, 0), 0.0, 0.0, neon("outline", (0.2, 0.9, 1.0), 6.0), spacing=1.02)
    o.data.offset = 0.09
    o.data.fill_mode = "NONE"
    o.data.bevel_depth = 0.03
    return t


def bloom(path_in, path_out, alpha=False):
    img = bpy.data.images.load(path_in)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    rgb = px[..., :3]
    lum = rgb.max(axis=2, keepdims=True)
    bright = rgb * np.clip((lum - 0.75) / 0.6, 0, 1)

    def blur(a, r):
        # three box passes along each axis: about a Gaussian
        for _ in range(3):
            for ax in (0, 1):
                c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode="edge"), axis=ax)
                a = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
        return a
    glow = 0.55 * blur(bright, max(2, w // 220)) + 0.45 * blur(bright, max(4, w // 60))
    out = rgb + glow
    res = np.concatenate([np.clip(out, 0, 1), px[..., 3:4] if alpha else np.ones_like(lum)], axis=2)
    if alpha:
        # the glow visible over any background
        a = np.clip(np.maximum(px[..., 3:4], glow.max(axis=2, keepdims=True) * 1.2), 0, 1)
        res[..., 3:4] = a
    o = bpy.data.images.new("o", w, h, alpha=True)
    o.pixels = res.ravel()
    o.filepath_raw = path_out
    o.file_format = "PNG"
    o.save()


def render(s, w, h, path, transparent=False):
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.color_depth = "16"
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def sun():
    # a disc behind the rings: amber at the top to pink, cut by bands in its lower half
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=5.0, fill_type="NGON", location=(0, 23, 5.6), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    m = bpy.data.materials.new("sun")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    r = ramp.color_ramp
    r.elements[0].position = 0.0
    r.elements[0].color = (1.0, 0.05, 0.45, 1)
    r.elements[1].position = 1.0
    r.elements[1].color = (1.0, 0.75, 0.2, 1)
    # (the circle's Generated y runs 0..1 bottom to top once rotated upright: its local y)
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6
    nt.links.new(ramp.outputs[0], em.inputs["Color"])
    # bands: y*14 fract < a width that grows toward the bottom, in the lower 55%
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 13.0
    nt.links.new(sep.outputs["Y"], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    wid = nt.nodes.new("ShaderNodeMapRange")
    wid.inputs["From Min"].default_value = 0.0
    wid.inputs["From Max"].default_value = 0.55
    wid.inputs["To Min"].default_value = 0.6
    wid.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Y"], wid.inputs["Value"])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
    nt.links.new(fr.outputs[0], lt.inputs[0]); nt.links.new(wid.outputs[0], lt.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt.outputs[0], mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    o.data.materials.append(m)


def cover():
    s = reset()
    world(s)
    floor()
    wave("w1", (0.15, 0.85, 1.0), 9.0, 6.0, 1.9, 0.5, 3, 2, 2.2, 0.0)
    wave("w2", (1.0, 0.2, 0.75), 9.0, 9.0, 2.3, 0.7, 2, 5, 3.0, 1.3)
    wave("w3", (1.0, 0.62, 0.15), 7.0, 12.0, 2.9, 0.55, 5, 1, 1.4, 2.2, width=0.045)
    logo(4.5)
    tag = text("SYNTH FIRMWARES ON THE TRIMUI BRICK", "Barlow-SemiBold.ttf", 0.5, (0, -1.0, 1.55), (math.radians(90), 0, 0), 0.0, 0.0, neon("tag", (0.92, 0.94, 1.0), 2.2), spacing=1.25)
    # a sun of sorts behind: a big ring, the FM operator's dial
    bpy.ops.mesh.primitive_torus_add(major_radius=6.2, minor_radius=0.05, location=(0, 22, 5.6), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(neon("ring", (1.0, 0.35, 0.7), 4.0))
    bpy.ops.mesh.primitive_torus_add(major_radius=5.4, minor_radius=0.025, location=(0, 22.2, 5.6), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(neon("ring2", (0.3, 0.8, 1.0), 2.5))
    sun()
    area((-9, -6, 9), (math.radians(50), 0, math.radians(-50)), 5000, (1.0, 0.3, 0.7), 6)
    area((9, -6, 7), (math.radians(55), 0, math.radians(50)), 4400, (0.3, 0.75, 1.0), 6)
    area((0, -10, 14), (math.radians(30), 0, 0), 2200, (1, 1, 1), 10)
    camera((0, -18.5, 3.6), (0, 0, 3.75), 34)
    raw = os.path.join(OUT, "cover-raw.png")
    render(s, 1024, 768, raw)
    bloom(raw, os.path.join(OUT, "cover.png"))


def marquee():
    s = reset()
    world(s, sky=False)
    logo(0.0)
    area((-9, -6, 6), (math.radians(60), 0, math.radians(-50)), 2500, (1.0, 0.3, 0.7), 6)
    area((9, -6, 4), (math.radians(65), 0, math.radians(50)), 2200, (0.3, 0.75, 1.0), 6)
    area((0, -10, 10), (math.radians(40), 0, 0), 900, (1, 1, 1), 10)
    camera((0, -20, 0.2), (0, 0, 0.0), 50)
    raw = os.path.join(OUT, "marquee-raw.png")
    render(s, 1000, 400, raw, transparent=True)
    bloom(raw, os.path.join(OUT, "marquee.png"), alpha=True)


if WHAT in ("cover", "both"):
    cover()
if WHAT in ("marquee", "both"):
    marquee()
