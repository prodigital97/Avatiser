#!/usr/bin/env python3
"""Nu Skin Vitamin C "Wakes on Contact": Blender previs animatic (headless bpy 5.3).

Builds each shot of the shot list with a real-size product twin (15 ml airless pump: 2.8 cm wide, 5.0 cm teal body,
3.8 cm frosted overcap, label wrapped from the packshot) and simple proxies (finger, hand, head, resurrection-plant
rosette, serum pearls, water), sets the camera move for every frame and renders PNG frames, which
`build_animatic.py` cuts to picture with SFX.

  VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json python3 animatic.py LABEL.png OUT_DIR [--shots 1,2] [--res 720x1280]
      [--engine eevee|cycles] [--samples 16] [--step 1] [--skip-existing]
"""
import argparse, math, os, random, sys

import bpy
from mathutils import Euler, Matrix, Vector

FPS = 25
# shot id, name, first frame, frame count (cut list at 25 fps, 8.0 s; the end card S12 is drawn in post)
SHOTS = [
    (1, "pack-orbit", 0, 20), (2, "cap-lift", 20, 14), (3, "pump-press", 34, 8), (4, "dry-frond", 42, 10),
    (5, "unfurl", 52, 14), (6, "emulsion-macro", 66, 16), (7, "hand-swipe", 82, 12), (8, "cheek-press", 94, 10),
    (9, "pack-sun-finger", 104, 10), (10, "ripple", 114, 6), (11, "hero-low", 120, 50),
]

TEAL = (0.0, 0.42, 0.55)
SKIN = (0.62, 0.40, 0.29)
WHITE = (0.92, 0.92, 0.91)
SERUM = (0.95, 0.93, 0.88)
SUN = (1.0, 0.86, 0.66)

# ---------------------------------------------------------------------------------------------------- helpers

def ease(u):  # smoothstep in-out
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = min(max(u, 0.0), 1.0)
    return u ** 3


def lerp(a, b, u):
    if isinstance(a, (tuple, list, Vector)):
        return Vector([x + (y - x) * u for x, y in zip(a, b)])
    return a + (b - a) * u


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


def mat(name, color, rough=0.5, metal=0.0, trans=0.0, emit=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def set_color(m, color):
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)


def cyl(name, r, h, z0, m, verts=96, x=0.0, y=0.0, bevel=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z0 + h / 2))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = min(r, h) * 0.12; bv.segments = 4
    return o


def sphere(name, r, loc, m, scale=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name; o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def box(name, size, loc, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name; o.scale = size
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = 4
    return o


def capsule(name, r, length, m):
    """finger proxy along local -Z from its origin (the knuckle end) to a rounded tip"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=length, location=(0, 0, -length / 2))
    c = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=(0, 0, -length))
    t = bpy.context.active_object
    bpy.ops.object.select_all(action="DESELECT")
    c.select_set(True); t.select_set(True); bpy.context.view_layer.objects.active = c
    bpy.ops.object.join()
    c.name = name
    c.data.materials.clear(); c.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    # a fingernail hint on the back of the tip
    return c


def place(o, loc, aim=None, roll=0.0):
    """put o at loc, pointing its local -Z at aim"""
    o.location = Vector(loc)
    if aim is not None:
        d = (Vector(aim) - Vector(loc)).normalized()
        q = d.to_track_quat("-Z", "Y")
        o.rotation_euler = (q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")).to_euler()


def camera(lens=85, dof=None, fstop=4.0):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_width = 36
    cd.clip_start = 0.002
    c = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(c)
    bpy.context.scene.camera = c
    if dof:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    return c


def aim_cam(c, loc, target, roll_deg=0.0, lens=None):
    c.location = Vector(loc)
    d = (Vector(target) - Vector(loc)).normalized()
    q = d.to_track_quat("-Z", "Y")
    c.rotation_euler = (q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll_deg), 4, "Z")).to_euler()
    if lens:
        c.data.lens = lens
    if c.data.dof.use_dof:
        c.data.dof.focus_distance = (Vector(target) - Vector(loc)).length


def orbit(target, radius, azim_deg, height):
    a = math.radians(azim_deg)
    return (target[0] + radius * math.sin(a), target[1] - radius * math.cos(a), height)


def sun(strength=4.0, elev=35, azim=-60, angle=0.8, color=SUN):
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = strength; ld.angle = math.radians(angle); ld.color = color
    o = bpy.data.objects.new("sun", ld); bpy.context.scene.collection.objects.link(o)
    set_sun(o, elev, azim)
    return o


def set_sun(o, elev, azim):
    # light travels along -Z; point it from (azim, elev) toward the origin
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim)), "XYZ")


def area(loc, target, size, strength, color=(1, 1, 1)):
    ld = bpy.data.lights.new("area", "AREA"); ld.energy = strength; ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size; ld.color = color
    o = bpy.data.objects.new("area", ld); bpy.context.scene.collection.objects.link(o)
    place(o, loc, target)
    return o


def world(color=(0.93, 0.94, 0.95), strength=0.6):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength


def sweep(color=WHITE, z=0.0, y_back=0.6, size=4.0):
    """floor plus a curved back wall"""
    import bmesh
    me = bpy.data.meshes.new("sweep"); bm = bmesh.new()
    prof = []
    r = 0.4
    for i in range(0, 21):
        y = -size / 2 + (y_back - r + size / 2) * i / 20
        prof.append((y, z))
    for i in range(1, 17):
        a = math.radians(90 * i / 16)
        prof.append((y_back - r + r * math.sin(a), z + r - r * math.cos(a)))
    prof.append((y_back, z + 3.0))
    rows = []
    for x in (-size / 2, size / 2):
        rows.append([bm.verts.new((x, y, zz)) for y, zz in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("sweep", me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat("sweep", color, 0.8))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# ---------------------------------------------------------------------------------------------------- product twin

R_BODY, H_BODY, H_CAP = 0.014, 0.050, 0.038


def label_material(label_png):
    m = bpy.data.materials.new("label")
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.3
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    # front projection along -Y: u = x / (2R) + 0.5, v = z / H
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"
    mu.inputs[1].default_value = 1 / (2 * R_BODY); mu.inputs[2].default_value = 0.5
    L.new(sep.outputs["X"], mu.inputs[0])
    mv = N.new("ShaderNodeMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = 1 / H_BODY
    L.new(sep.outputs["Z"], mv.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(mu.outputs[0], comb.inputs["X"]); L.new(mv.outputs[0], comb.inputs["Y"])
    tex = N.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(label_png); tex.extension = "EXTEND"
    L.new(comb.outputs[0], tex.inputs["Vector"])
    # front half gets the label, the back half stays plain teal
    front = N.new("ShaderNodeMath"); front.operation = "LESS_THAN"; front.inputs[1].default_value = 0.0
    L.new(sep.outputs["Y"], front.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*TEAL, 1)
    L.new(front.outputs[0], mix.inputs["Factor"])
    L.new(tex.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def bottle(label_png, x=0.0, y=0.0, z=0.0, cap=True):
    """Nu Skin Vitamin C Serum 15 ml airless pump at real size. Returns dict of parts (origin at base centre)."""
    m_body = label_material(label_png)
    m_white = mat("pump_white", (0.95, 0.95, 0.95), 0.35)
    m_cap = mat("overcap", (0.93, 0.96, 0.98), 0.4, trans=0.6)
    root = bpy.data.objects.new("bottle", None); bpy.context.scene.collection.objects.link(root)
    body = cyl("body", R_BODY, H_BODY, 0.0, m_body)
    collar = cyl("collar", 0.0105, 0.010, H_BODY, m_white)
    act = cyl("actuator", 0.0085, 0.012, H_BODY + 0.012, m_white)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0022, depth=0.008,
                                        location=(0, -0.0105, H_BODY + 0.0195), rotation=(math.radians(90), 0, 0))
    nozzle = bpy.context.active_object; nozzle.data.materials.append(m_white)
    nozzle.parent = act; nozzle.matrix_parent_inverse = act.matrix_world.inverted()
    capo = cyl("cap", R_BODY + 0.0003, H_CAP, H_BODY - 0.002, m_cap) if cap else None
    for o in (body, collar, act, capo):
        if o:
            o.parent = root
    root.location = (x, y, z)
    return {"root": root, "body": body, "actuator": act, "nozzle": nozzle, "cap": capo,
            "pump_top": Vector((x, y, z + H_BODY + 0.024)), "nozzle_tip": Vector((x, y - 0.0145, z + H_BODY + 0.0195))}


def acrylic_cube(size=0.08, loc=(0, 0, 0)):
    m = mat("acrylic", (0.42, 0.72, 0.76), 0.12, coat=1.0)
    return box("cube", (size, size, size), (loc[0], loc[1], loc[2] + size / 2), m, bevel=0.003)


def rosette(n=11, segs=3, seg_len=0.019, width=0.011):
    """resurrection-plant proxy: n fronds, each a chain of segs hinged leaf segments. curl(c) sets the hinge angle."""
    m = mat("frond", (0.32, 0.22, 0.10), 0.85)
    fronds = []
    for i in range(n):
        yaw = 2 * math.pi * i / n
        piv = bpy.data.objects.new(f"frond{i}", None); bpy.context.scene.collection.objects.link(piv)
        piv.rotation_euler = (0, 0, yaw)
        chain, parent = [], piv
        for k in range(segs):
            h = bpy.data.objects.new(f"h{i}_{k}", None); bpy.context.scene.collection.objects.link(h)
            h.parent = parent
            h.location = (0, 0.004 if k == 0 else seg_len, 0)
            w = width * (1.0 - 0.25 * k)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            leaf = bpy.context.active_object
            leaf.scale = (w, seg_len, 0.0012)
            leaf.data.materials.append(m)
            bv = leaf.modifiers.new("b", "BEVEL"); bv.width = 0.0005; bv.segments = 2
            leaf.parent = h; leaf.location = (0, seg_len / 2, 0)
            chain.append(h); parent = h
        fronds.append(chain)
    return fronds, m


def set_curl(fronds, c, m, u_color):
    for chain in fronds:
        for k, h in enumerate(chain):
            h.rotation_euler = (math.radians(c * (1.0 + 0.3 * k)), 0, 0)
    set_color(m, tuple(lerp((0.32, 0.22, 0.10), (0.22, 0.42, 0.14), u_color)))


def head(loc=(0, 0, 0)):
    m = mat("skin", SKIN, 0.38, coat=0.25)
    hd = sphere("head", 0.08, loc, m, scale=(0.82, 0.95, 1.18))
    nose = sphere("nose", 0.016, (loc[0], loc[1] - 0.076, loc[2] - 0.005), m, scale=(0.8, 1.1, 1.6))
    neck = cyl("neck", 0.045, 0.12, loc[2] - 0.2, m, bevel=False); neck.location.x = loc[0]; neck.location.y = loc[1] + 0.01
    hair = sphere("hair", 0.083, (loc[0], loc[1] + 0.012, loc[2] + 0.02), mat("hair", (0.03, 0.025, 0.02), 0.5),
                  scale=(0.84, 0.92, 1.12))
    bun = sphere("bun", 0.03, (loc[0], loc[1] + 0.085, loc[2] - 0.03), hair.data.materials[0])
    return {"head": hd, "skin": m}


# ---------------------------------------------------------------------------------------------------- shots
# every builder returns frame(u, i) which sets the state for local frame i of n (u = i / (n - 1))

def s_pack_orbit(lab):
    sweep(); world(); acrylic_cube()
    b = bottle(lab, z=0.08)
    sun(4.5, 30, -55)
    area((0.5, -0.3, 0.35), (0, 0, 0.1), (0.6, 0.8), 25, (0.85, 0.95, 1.0))
    cam = camera(85)
    tgt = (0, 0, 0.08 + 0.044)

    def frame(u, i):
        e = ease(u)
        aim_cam(cam, orbit(tgt, lerp(0.50, 0.27, e), lerp(-50, 4, e), lerp(0.19, 0.13, e)), tgt, lerp(0, -7, e))
    return frame


def s_cap_lift(lab):
    sweep(); world(); acrylic_cube()
    b = bottle(lab, z=0.08)
    sun(4.5, 30, -55)
    area((0.5, -0.3, 0.35), (0, 0, 0.1), (0.6, 0.8), 25, (0.85, 0.95, 1.0))
    cam = camera(100, dof=True, fstop=5.6)

    def frame(u, i):
        b["cap"].location.z = H_BODY - 0.002 + 0.075 * ease_in(u * 1.1)
        tgt = (0, 0, 0.08 + 0.058)
        aim_cam(cam, orbit(tgt, lerp(0.19, 0.165, u), 8, lerp(0.15, 0.147, u)), tgt, -3)
    return frame


def s_pump_press(lab):
    sweep(); world(); acrylic_cube()
    b = bottle(lab, z=0.08, cap=False)
    sun(4.5, 30, -55)
    area((0.5, -0.3, 0.35), (0, 0, 0.1), (0.6, 0.8), 25, (0.85, 0.95, 1.0))
    finger = capsule("finger", 0.0085, 0.07, mat("skin", SKIN, 0.4))
    pearl = sphere("pearl", 0.004, b["nozzle_tip"], mat("serum", SERUM, 0.15, coat=0.6))
    cam = camera(100, dof=True, fstop=8)
    top = b["pump_top"]

    def frame(u, i):
        press = 0.003 * ease(min(u * 2, 1))
        b["actuator"].location.z = H_BODY + 0.012 - press
        place(finger, (top.x + 0.004, top.y + 0.01, top.z + 0.07 - press), (top.x, top.y, top.z - press - 0.01))
        s = ease_out(max(u - 0.3, 0) / 0.7)
        pearl.scale = (s, s, s * 1.15)
        pearl.location = b["nozzle_tip"] + Vector((0, -0.004 * s, -press - 0.001 * s))
        tgt = (0, -0.008, top.z - 0.002)
        aim_cam(cam, orbit(tgt, lerp(0.20, 0.18, u), -28, top.z + 0.03), tgt, 2)
    return frame


def _stone_set():
    sweep((0.86, 0.85, 0.83)); world((0.95, 0.94, 0.92), 0.55)
    box("slab", (0.3, 0.3, 0.02), (0, 0, -0.01), mat("stone", (0.82, 0.80, 0.77), 0.9))
    sun(5.0, 35, -60)


def s_dry_frond(lab):
    _stone_set()
    fr, m = rosette()
    pearl = sphere("pearl", 0.0045, (0, 0, 0.15), mat("serum", SERUM, 0.15, coat=0.6), scale=(1, 1, 1.25))
    cam = camera(100, dof=True, fstop=4)

    def frame(u, i):
        set_curl(fr, 48, m, 0.0)
        pearl.location.z = lerp(0.14, 0.03, ease_in(u))
        tgt = (0, 0, 0.012)
        aim_cam(cam, orbit(tgt, 0.36, -10, lerp(0.24, 0.235, u)), tgt, 0)
    return frame


def s_unfurl(lab):
    _stone_set()
    fr, m = rosette()
    pool = cyl("pool", 0.004, 0.0015, 0.0, mat("serum", SERUM, 0.2, coat=0.6), bevel=False)
    cam = camera(100, dof=True, fstop=4)

    def frame(u, i):
        e = ease_out(u)
        set_curl(fr, lerp(48, 3, e), m, e)
        pool.scale = (lerp(1, 9, e), lerp(1, 9, e), 1)
        tgt = (0, 0, 0.008)
        aim_cam(cam, orbit(tgt, lerp(0.36, 0.22, ease(u)), lerp(-10, 20, ease(u)), lerp(0.235, 0.17, u)), tgt,
                lerp(0, 6, u))
    return frame


def s_emulsion(lab):
    world((0.98, 0.96, 0.92), 1.2)
    back = box("milk", (0.6, 0.002, 0.6), (0, 0.06, 0), mat("milk", (0.97, 0.95, 0.9), 0.4, emit=1.6))
    rnd = random.Random(3)
    beads = []
    m_gold = mat("bead", (1.0, 0.62, 0.18), 0.02, trans=0.35, coat=1.0)
    for k in range(110):
        r = rnd.choice([0.0005, 0.0008, 0.0012, 0.0018, 0.0028, 0.004, 0.006])
        p = Vector((rnd.uniform(-0.035, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(-0.08, 0.05)))
        beads.append((sphere(f"b{k}", r, p, m_gold, seg=24), p, rnd.uniform(0.7, 1.3)))
    sun(2.5, 10, 180, color=(1.0, 0.9, 0.75))
    cam = camera(100, dof=True, fstop=16)

    def frame(u, i):
        for o, p, sp in beads:
            o.location = p + Vector((0.018, 0, 0.03)) * u * sp
        aim_cam(cam, (0, -0.16, 0.0), (0, 0, 0.0), lerp(-28, -24, u))
    return frame


def s_hand_swipe(lab):
    sweep((0.9, 0.9, 0.89)); world((0.95, 0.94, 0.92), 0.6)
    m_skin = mat("skin", SKIN, 0.38, coat=0.25)
    hand = sphere("hand", 0.05, (0, 0, 0.0), m_skin, scale=(1.8, 1.1, 0.22))
    stroke = cyl("stroke", 0.004, 0.0025, 0.0108, mat("serum", SERUM, 0.2, coat=0.7), bevel=False)
    stroke.rotation_euler = (0, 0, 0)
    finger = capsule("finger", 0.0085, 0.08, m_skin)
    sun(5.0, 35, -60)
    cam = camera(85, dof=True, fstop=4)

    def frame(u, i):
        x = lerp(-0.045, 0.03, ease(u))
        place(finger, (x - 0.05, -0.02, 0.07), (x, 0.0, 0.012))
        L = max(x + 0.045, 0.001)
        stroke.scale = (1, 1, 1)
        stroke.dimensions = (L, 0.012, 0.003)
        stroke.location = (-0.045 + L / 2, 0.0, 0.0108)
        aim_cam(cam, (0.0, -0.075, 0.17), (-0.005, 0, 0.008), -4, lens=50)
    return frame


def s_cheek_press(lab):
    world((0.95, 0.95, 0.95), 0.6); sweep()
    hd = head((0, 0.0, 0.25))
    m_skin = hd["skin"]
    f1 = capsule("f1", 0.0085, 0.08, m_skin); f2 = capsule("f2", 0.0085, 0.075, m_skin)
    sun(5.0, 35, -60)
    cam = camera(85, dof=True, fstop=5.6)
    cheek = Vector((-0.052, -0.045, 0.24))

    def frame(u, i):
        push = 0.004 * math.sin(math.pi * ease(u))
        n = Vector((-0.75, -0.6, 0.0)).normalized()
        place(f1, cheek + n * (0.08 - push) + Vector((0, 0, 0.01)), cheek + Vector((0, 0, 0.01)))
        place(f2, cheek + n * (0.078 - push) + Vector((0, 0, -0.008)), cheek + Vector((0, 0, -0.008)))
        tgt = cheek + Vector((0.01, 0, 0.012))
        aim_cam(cam, tgt + Vector((-0.17, -0.22, 0.03)) * lerp(1.5, 1.3, u), tgt, -4)
    return frame


def s_pack_sun_finger(lab):
    sweep(); world(); acrylic_cube()
    b = bottle(lab, z=0.08, cap=False)
    s = sun(5.0, 30, -55)
    area((0.5, -0.3, 0.35), (0, 0, 0.1), (0.6, 0.8), 25, (0.85, 0.95, 1.0))
    finger = capsule("finger", 0.0085, 0.08, mat("skin", SKIN, 0.4))
    cam = camera(70)
    top = b["pump_top"]

    def frame(u, i):
        set_sun(s, 30, lerp(-70, -45, u))
        place(finger, (top.x + 0.05, top.y, top.z + 0.2 - 0.12 * ease_out(u)), (top.x + 0.01, top.y, top.z - 0.05))
        tgt = (0, 0, 0.12)
        aim_cam(cam, orbit(tgt, lerp(0.55, 0.45, u), -6, 0.15), tgt, 0)
    return frame


def s_ripple(lab):
    world((0.9, 0.96, 0.97), 0.8)
    bpy.ops.mesh.primitive_plane_add(size=0.4, location=(0, 0, 0))
    water = bpy.context.active_object
    sub = water.modifiers.new("sub", "SUBSURF"); sub.levels = 6; sub.render_levels = 6; sub.subdivision_type = "SIMPLE"
    wv = water.modifiers.new("wave", "WAVE")
    wv.height = 0.003; wv.width = 0.006; wv.narrowness = 1.2; wv.speed = 0.0016; wv.falloff_radius = 0.06
    water.data.materials.append(mat("water", (0.30, 0.70, 0.75), 0.03, trans=0.6, coat=0.5))
    bpy.ops.object.shade_smooth()
    floor = box("floor", (0.4, 0.4, 0.01), (0, 0, -0.02), mat("teal", (0.1, 0.5, 0.58), 0.5))
    pearl = sphere("pearl", 0.0045, (0, 0, 0.03), mat("serum", SERUM, 0.15, coat=0.6), scale=(1, 1, 1.25))
    sun(4.0, 45, -40)
    cam = camera(60, dof=True, fstop=5.6)

    def frame(u, i):
        wv.time_offset = -lerp(0, 25, u)
        bpy.context.scene.frame_set(int(lerp(1, 26, u)))
        pearl.location.z = lerp(0.03, -0.004, ease_in(u))
        aim_cam(cam, (0, -0.11, 0.035), (0, 0, 0.006), 0)
    return frame


def s_hero(lab):
    world((0.97, 0.98, 1.0), 1.1)
    hd = head((0.025, 0.2, 0.12))
    b = bottle(lab, x=0.0, y=0.0, z=0.0)
    b["root"].rotation_euler = (math.radians(-8), math.radians(6), 0)
    m_skin = hd["skin"]
    palm = sphere("palm", 0.04, (0.012, 0.03, 0.025), m_skin, scale=(0.9, 0.45, 1.1))
    fingers = []
    for k, (zz, ln) in enumerate(((0.040, 0.06), (0.026, 0.066), (0.012, 0.06))):
        f = capsule(f"fg{k}", 0.0082, ln, m_skin)
        place(f, (0.03, 0.022, zz), (-0.012, -0.016, zz - 0.004))
        fingers.append(f)
    thumb = capsule("thumb", 0.0095, 0.05, m_skin); place(thumb, (-0.04, 0.0, 0.0), (-0.012, -0.018, 0.028))
    sunball = sphere("sundisc", 0.12, (-0.5, 1.6, 0.9), mat("sunball", (1.0, 0.92, 0.75), 0.5, emit=30.0))
    s = sun(5.0, 20, 160, angle=1.5)
    area((0.0, -0.4, -0.1), (0, 0, 0.04), (0.6, 0.6), 18, (1.0, 0.96, 0.9))
    rnd = random.Random(5)
    floats = []
    m_f = mat("floatpearl", (0.99, 0.95, 0.85), 0.1, trans=0.6, coat=0.8)
    for k in range(18):
        p = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.05, 0.25), rnd.uniform(-0.05, 0.2)))
        floats.append((sphere(f"fp{k}", rnd.choice([0.0015, 0.0025, 0.004]), p, m_f, seg=24), p))
    cam = camera(50, dof=True, fstop=4)

    def frame(u, i):
        for o, p in floats:
            o.location = p + Vector((0.006, 0, 0.02)) * u
        tgt = (0.0, 0.0, 0.06)
        aim_cam(cam, orbit(tgt, lerp(0.30, 0.26, u), lerp(-14, -4, u), lerp(-0.05, -0.04, u)), tgt, lerp(-6, 0, u))
        cam.data.dof.focus_distance = (Vector(tgt) - cam.location).length
    return frame


BUILDERS = {1: s_pack_orbit, 2: s_cap_lift, 3: s_pump_press, 4: s_dry_frond, 5: s_unfurl, 6: s_emulsion,
            7: s_hand_swipe, 8: s_cheek_press, 9: s_pack_sun_finger, 10: s_ripple, 11: s_hero}


def setup_render(s, w, h, engine, samples):
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.fps = FPS
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    if engine == "cycles":
        s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples
        s.cycles.use_denoising = True
    else:
        s.render.engine = "BLENDER_EEVEE"
        s.eevee.taa_render_samples = samples
        try:
            s.eevee.use_raytracing = True
        except AttributeError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("label"); ap.add_argument("out")
    ap.add_argument("--shots", default="")
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--engine", default="eevee")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--step", type=int, default=1, help="render every Nth frame (drafts)")
    ap.add_argument("--skip-existing", action="store_true",
                    help="skip frames already rendered (bpy can segfault after ~30 renders in one process; rerun to resume)")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    w, h = map(int, a.res.split("x"))
    want = {int(x) for x in a.shots.split(",") if x} or set(BUILDERS)
    os.makedirs(a.out, exist_ok=True)
    for sid, name, f0, n in SHOTS:
        if sid not in want:
            continue
        s = reset()
        frame = BUILDERS[sid](os.path.abspath(a.label))
        setup_render(s, w, h, a.engine, a.samples)
        for i in range(0, n, a.step):
            u = i / max(n - 1, 1)
            frame(u, i)
            fp = os.path.join(os.path.abspath(a.out), f"f{f0 + i:04d}.png")
            if a.skip_existing and os.path.exists(fp) and os.path.getsize(fp) > 0:
                continue
            s.render.filepath = fp
            bpy.ops.render.render(write_still=True)
        print(f"S{sid} {name}: {n} frames", flush=True)


if __name__ == "__main__":
    main()
