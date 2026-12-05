#!/usr/bin/env python3
"""IKONIC "Blender breakdown" reel: model, animate and render one product in two passes.

The style comes from a Blender breakdown reel: the same animation shown three ways, stacked. Top is the viewport
(flat blue clay, grid, orange rig gizmos), middle is the final render (black product floating on a grey studio
gradient), bottom is the graph editor. Parts fly in and lock, the product whips round, then a light beam or heat
flash whites out into the end card. This script makes the first two panels and the curve data for the third;
compose_breakdown.py stacks them.

Products are built to real size from primitives (lofted rings, boxes, curves), from the client's own films:
  dryer         IKONIC Dynamite: matte black barrel, rose-gold racetrack trim with DYNAMITE, rear mesh intake with a
                copper ring, flat concentrator nozzle, angled handle with copper diamond buttons
  straightener  IKONIC Pro Titanium Shine 3.0: long matte black arms, silver plates, chrome accent, power button

usage (headless bpy; Workbench/EEVEE need a Vulkan driver, e.g. VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json):
  python3 ikonic_breakdown.py dryer|straightener OUT_DIR --pass clay|final|curves [--frames 1-156] [--samples 24]
  python3 ikonic_breakdown.py dryer OUT_DIR --pass still --frames 60     (one clay + one final frame, for checks)
writes OUT_DIR/clay/####.png, OUT_DIR/final/####.png (RGBA, transparent background), OUT_DIR/curves.json
"""
import argparse, json, math, os, sys

import bpy  # noqa: I001 (bpy first: it makes bmesh and bpy_extras importable)
import bmesh
from bpy_extras import anim_utils

FPS = 24
ANIM_END = 4.8          # seconds of product animation; the end card follows in compose_breakdown.py
TOTAL = 6.5
W, H = 1080, 608
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_REG = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

CLAY_BLUE = (0.36, 0.58, 0.76, 1)   # viewport display colour of every product part
GIZMO_ORANGE = (0.95, 0.42, 0.08, 1)


def f(sec):
    return 1 + round(sec * FPS)


# ---------------------------------------------------------------- scene helpers

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, f(TOTAL)
    return s


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    return link(o, parent)


def mat(name, base, rough=0.4, metal=0.0, clay=CLAY_BLUE, emit=None, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 0.0
    m.diffuse_color = clay           # what Workbench (the "viewport" pass) shows
    return m


def brushed(m, scale=(2.0, 400.0, 2.0), strength=0.08):
    """Fine stretched-noise bump: brushed metal for plates and chrome."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    nz.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh_obj(name, bm, material, parent=None, subsurf=1, smooth=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    me.materials.append(material)
    if subsurf:
        m = o.modifiers.new("sub", "SUBSURF")
        m.levels, m.render_levels = subsurf, subsurf
    return link(o, parent)


def loft(rings, n=48, cap=True):
    """rings: [(x, half_y, half_z, z0, p)]: superellipse cross-sections along x, joined into a skin."""
    bm = bmesh.new()
    loops = []
    for x, ay, az, z0, p in rings:
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            y = ay * math.copysign(abs(c) ** (2 / p), c)
            z = z0 + az * math.copysign(abs(s) ** (2 / p), s)
            ring.append(bm.verts.new((x, y, z)))
        loops.append(ring)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        for ring in (loops[0], loops[-1]):
            c = bm.verts.new(tuple(sum(v.co[k] for v in ring) / n for k in range(3)))
            for i in range(n):
                bm.faces.new((ring[i], ring[(i + 1) % n], c))
    return bm


def box(dims, center=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = (center[0] + v.co.x * dims[0], center[1] + v.co.y * dims[1], center[2] + v.co.z * dims[2])
    return bm


def bevel(o, width, segs=3):
    """Bevel goes before any subdivision: drop the subsurf, add the bevel, re-add the subsurf."""
    lv = None
    if "sub" in o.modifiers:
        lv = o.modifiers["sub"].levels
        o.modifiers.remove(o.modifiers["sub"])
    m = o.modifiers.new("bev", "BEVEL")
    m.width, m.segments = width, segs
    m.limit_method = "NONE"
    if lv:
        sub = o.modifiers.new("sub", "SUBSURF")
        sub.levels = sub.render_levels = lv
    return o


def text(name, body, size, material, parent, loc, rot, font=FONT_BOLD, spacing=1.0, wrap=None, offset=0.0003):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.space_character = spacing
    cu.extrude = size * 0.02
    cu.resolution_u = 6
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(material)
    link(o, parent)
    if wrap is not None:
        try:
            m = o.modifiers.new("wrap", "SHRINKWRAP")
            m.target, m.offset = wrap, offset
            m.wrap_method = "NEAREST_SURFACEPOINT"
            m.wrap_mode = "OUTSIDE_SURFACE"
        except Exception as e:   # older builds without shrinkwrap on text: the text just sits flat
            print("shrinkwrap on text failed:", e)
    return o


def tube_curve(name, pts, radius, material, parent, cyclic=True):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(material)
    return link(o, parent)


def torus(name, major, minor, material, parent, loc=(0, 0, 0), rot=(0, 0, 0), n=64, m=12):
    bm = bmesh.new()
    rings = []
    for i in range(n):
        u = 2 * math.pi * i / n
        ring = []
        for j in range(m):
            v = 2 * math.pi * j / m
            r = major + minor * math.cos(v)
            ring.append(bm.verts.new((r * math.cos(u), r * math.sin(u), minor * math.sin(v))))
        rings.append(ring)
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(m):
            k = (j + 1) % m
            bm.faces.new((a[j], a[k], b[k], b[j]))
    o = mesh_obj(name, bm, material, parent, subsurf=0)
    o.location, o.rotation_euler = loc, rot
    return o


def cylinder(name, r, depth, material, parent, loc=(0, 0, 0), rot=(0, 0, 0), segs=48, sub=1):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=depth)
    o = mesh_obj(name, bm, material, parent, subsurf=0)
    o.location, o.rotation_euler = loc, rot
    if sub:
        bevel(o, min(r, depth) * 0.25, 2)
    return o


# ---------------------------------------------------------------- keyframes

def key(o, path, frame, value, interp="BEZIER", easing="AUTO", data=None):
    """Set value, key it, and set the interpolation of the segment that starts at this key."""
    target = data if data is not None else o
    if isinstance(value, (tuple, list)):
        setattr(target, path, value)
    else:
        setattr(target, path, value)
    target.keyframe_insert(path, frame=frame)
    ad = target.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        if fc.data_path != path:
            continue
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame) < 0.01:
                kp.interpolation = interp
                if interp not in ("BEZIER", "CONSTANT", "LINEAR"):
                    kp.easing = easing


def key_input(material, socket, frame, value, interp="BEZIER", easing="AUTO"):
    sock = material.node_tree.nodes["Principled BSDF"].inputs[socket]
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)
    ad = material.node_tree.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame) < 0.01:
                kp.interpolation = interp
                if interp not in ("BEZIER", "CONSTANT", "LINEAR"):
                    kp.easing = easing


def fly_in(o, start_offset, t0, t1, rot_from=None):
    """Part waits off-screen, then flies to its rest pose and locks with a small overshoot."""
    rest = tuple(o.location)
    far = tuple(r + d for r, d in zip(rest, start_offset))
    key(o, "location", 1, far, "CONSTANT")
    key(o, "location", f(t0), far, "BACK", "EASE_OUT")
    key(o, "location", f(t1), rest)
    if rot_from is not None:
        rest_r = tuple(o.rotation_euler)
        key(o, "rotation_euler", 1, rot_from, "CONSTANT")
        key(o, "rotation_euler", f(t0), rot_from, "EXPO", "EASE_OUT")
        key(o, "rotation_euler", f(t1), rest_r)


def pop_in(o, t0, t1):
    s = tuple(o.scale)
    key(o, "scale", 1, (0, 0, 0), "CONSTANT")
    key(o, "scale", f(t0), (0, 0, 0), "BACK", "EASE_OUT")
    key(o, "scale", f(t1), s)


# ---------------------------------------------------------------- shared materials

def materials():
    return {
        "black": mat("soft_black", (0.004, 0.004, 0.0045), rough=0.34, coat=0.35),
        "black2": mat("black_gloss", (0.003, 0.003, 0.0035), rough=0.2),
        "graphite": mat("graphite", (0.03, 0.03, 0.032), rough=0.5),
        "copper": mat("rose_gold", (0.80, 0.40, 0.26), rough=0.3, metal=1.0),
        "chrome": brushed(mat("chrome", (0.9, 0.9, 0.92), rough=0.12, metal=1.0), strength=0.02),
        "plate": brushed(mat("titanium_plate", (0.80, 0.81, 0.83), rough=0.24, metal=1.0, emit=(1.0, 0.42, 0.08))),
        "print": mat("print_grey", (0.42, 0.42, 0.44), rough=0.45),
        "grille": mat("grille", (0.015, 0.015, 0.016), rough=0.55),
        "led": mat("led", (0.2, 0.2, 0.2), rough=0.4, emit=(1.0, 0.95, 0.9)),
        "gizmo": mat("gizmo", (1, 0.4, 0.05), clay=GIZMO_ORANGE),
        "axisline": mat("axis_line", (0.6, 0.8, 1.0), clay=(0.55, 0.78, 0.92, 1)),
        "grid": mat("grid", (0.3, 0.3, 0.3), clay=(0.105, 0.105, 0.11, 1)),
        "xaxis": mat("x_axis", (0.6, 0.2, 0.2), clay=(0.55, 0.2, 0.22, 1)),
        "yaxis": mat("y_axis", (0.3, 0.5, 0.2), clay=(0.32, 0.5, 0.16, 1)),
    }


def grille_texture(m, scale=260.0):
    """Hex-ish perforated mesh: Voronoi cells mixed into the grille's colour and bump."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = scale
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.06
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.055, 1)
    ramp.color_ramp.elements[1].position = 0.1
    ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(vo.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])


def beam_material(color=(0.85, 0.92, 1.0)):
    """Light beam: emission that fades along its length and toward its edges."""
    m = bpy.data.materials.new("beam")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.diffuse_color = (0.55, 0.78, 0.92, 0.0)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    flip = nt.nodes.new("ShaderNodeMath"); flip.operation = "SUBTRACT"; flip.inputs[0].default_value = 1.0
    along = nt.nodes.new("ShaderNodeMath"); along.operation = "POWER"; along.inputs[1].default_value = 2.6
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    gain = nt.nodes.new("ShaderNodeMath"); gain.operation = "MULTIPLY"; gain.name = "gain"
    gain.inputs[1].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = 14.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], flip.inputs[1])
    nt.links.new(flip.outputs[0], along.inputs[0])
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    sq = nt.nodes.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 3.0
    nt.links.new(inv.outputs[0], sq.inputs[0])
    nt.links.new(along.outputs[0], mul.inputs[0])
    nt.links.new(sq.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], gain.inputs[0])
    nt.links.new(gain.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def beam(name, length, r_near, r_far, parent, loc, rot, color=(0.85, 0.92, 1.0)):
    """Cone along local +X: narrow end at the origin (so scaling X grows it outward), wide end at `length`."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=r_near, radius2=r_far, depth=length)
    for v in bm.verts:                 # created along Z, centred on 0: lay it along +X starting at 0
        x, y, z = v.co
        v.co = (z + length / 2, y, x)
    m = beam_material(color)
    o = mesh_obj(name, bm, m, parent, subsurf=0)
    o.location, o.rotation_euler = loc, rot
    o.visible_shadow = False
    return o, m


# ---------------------------------------------------------------- products

def dryer(M, root):
    """IKONIC Dynamite. Origin of `body` is the barrel axis; nozzle points to -X."""
    body = empty("dryer", (-0.005, 0, 0.035), root)
    prof = [(-0.075, 0.0205), (-0.072, 0.0228), (-0.060, 0.0250), (-0.040, 0.0320), (-0.020, 0.0410),
            (0.010, 0.0455), (0.050, 0.0468), (0.080, 0.0460), (0.092, 0.0445), (0.097, 0.0410)]
    shell = mesh_obj("barrel", loft([(x, r, r, 0, 2) for x, r in prof]), M["black"], body)

    def r_at(x):
        for (x0, r0), (x1, r1) in zip(prof, prof[1:]):
            if x0 <= x <= x1:
                return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
        return prof[-1][1]

    outlet = cylinder("outlet", 0.0195, 0.002, M["grille"], body, (-0.0755, 0, 0), (0, math.pi / 2, 0), sub=0)
    grille_texture(M["grille"])
    # rear intake: grille disk + rose-gold ring fly in together
    rear = empty("rear_intake", (0.0, 0, 0), body)
    cylinder("intake_mesh", 0.0385, 0.004, M["grille"], rear, (0.0965, 0, 0), (0, math.pi / 2, 0), sub=0)
    torus("intake_ring", 0.0405, 0.0022, M["copper"], rear, (0.0955, 0, 0), (0, math.pi / 2, 0))
    torus("intake_lip", 0.0428, 0.0018, M["black2"], rear, (0.0948, 0, 0), (0, math.pi / 2, 0))
    # handle under the rear half, leaning back a little
    handle = empty("handle", (0.032, 0, -0.030), body)
    hb = box((0.036, 0.031, 0.122), (0, 0, -0.061))
    h = mesh_obj("grip", hb, M["black"], handle, subsurf=2)
    bevel(h, 0.006, 3)
    taper = h.modifiers.new("taper", "SIMPLE_DEFORM")
    taper.deform_method, taper.deform_axis, taper.factor = "TAPER", "Z", 0.25
    handle.rotation_euler = (0, math.radians(-14), 0)
    for i, z in enumerate((-0.030, -0.050)):
        d = mesh_obj(f"button_{i}", box((0.009, 0.004, 0.009), (0, 0, 0)), M["copper"], handle, subsurf=0)
        bevel(d, 0.0012, 2)
        d.location, d.rotation_euler = (0.0, -0.0158, z), (0, math.radians(45), 0)
    for i, z in enumerate((-0.072, -0.084)):
        c = mesh_obj(f"chevron_{i}", box((0.003, 0.010, 0.0016), (0, 0, 0)), M["copper"], handle, subsurf=0)
        c.location, c.rotation_euler = (0.0178, -0.004, z), (math.radians(-30), 0, 0)
    # rose-gold racetrack trim on the camera side (-Y), drawn onto the barrel surface
    pts = []
    x0, x1, hh = 0.004, 0.072, 0.0115
    for i in range(40):                                  # top edge, rear to front
        pts.append((x1 - (x1 - x0) * i / 39, hh))
    for i in range(1, 20):                               # front half-round
        a = math.pi / 2 + math.pi * i / 20
        pts.append((x0 + hh * math.cos(a), hh * math.sin(a)))
    for i in range(40):
        pts.append((x0 + (x1 - x0) * i / 39, -hh))
    for i in range(1, 20):
        a = -math.pi / 2 + math.pi * i / 20
        pts.append((x1 + hh * math.cos(a), hh * math.sin(a)))
    surf = [(x, -math.sqrt(max(r_at(x) ** 2 - z * z, 1e-8)) - 0.0006, z) for x, z in pts]
    trim = tube_curve("trim", surf, 0.0011, M["copper"], body)
    text("DYNAMITE", "DYNAMITE", 0.0072, M["print"], body, (0.040, -r_at(0.04) - 0.0004, 0),
         (math.pi / 2, 0, 0), font=FONT_REG, spacing=1.25, wrap=shell)
    text("IKONIC", "IKONIC", 0.0085, M["print"], body, (-0.022, -r_at(-0.022) - 0.0004, 0.004),
         (math.pi / 2, 0, 0), font=FONT_BOLD, spacing=1.1, wrap=shell)
    # concentrator nozzle: round neck lofted into a tall flat slot
    rings = []
    for k in range(9):
        t = k / 8
        x = -0.074 - 0.058 * t
        ay = 0.0225 + (0.0058 - 0.0225) * t
        az = 0.0225 + (0.0255 - 0.0225) * t
        rings.append((x, ay, az, 0, 2 + 4 * t))
    nb = loft(rings, cap=False)
    noz = mesh_obj("nozzle", nb, M["black2"], body, subsurf=0)
    sol = noz.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.0016
    sub = noz.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
    nozzle = empty("nozzle_rig", (0, 0, 0), body)
    noz.parent = nozzle
    return {"body": body, "shell": shell, "rear": rear, "handle": handle, "trim": trim, "nozzle": nozzle,
            "texts": [o for o in bpy.data.objects if o.type == "FONT"], "nozzle_tip": (-0.132, 0, 0), "r_at": r_at}


def straightener(M, root):
    """IKONIC Pro Titanium Shine 3.0. Hinge at x=0, plates toward the tip at +X; top arm opens about the hinge."""
    body = empty("straightener", (-0.14, 0, 0), root)

    def arm_rings(z0, sign):
        xs = [-0.004, 0.0, 0.02, 0.06, 0.12, 0.150, 0.268, 0.281, 0.288]
        hw = [0.010, 0.0130, 0.0145, 0.0160, 0.0195, 0.0210, 0.0210, 0.0190, 0.0120]
        hh = [0.005, 0.0068, 0.0075, 0.0075, 0.0078, 0.0080, 0.0080, 0.0072, 0.0042]
        return [(x, w, h, z0 + sign * (0.0002 if 0.15 <= x <= 0.27 else 0), 4) for x, w, h in zip(xs, hw, hh)]

    low = mesh_obj("arm_low", loft(arm_rings(-0.0098, -1)), M["black"], body, subsurf=2)
    hinge = empty("hinge", (0.004, 0, 0), body)
    top = mesh_obj("arm_top", loft(arm_rings(0.0098, 1)), M["black"], hinge, subsurf=2)
    top.location = (-0.004, 0, 0)
    plates = []
    for name, parent, zc, off in (("plate_low", body, -0.0013, (0, 0, -0.45)), ("plate_top", top, 0.0013, (0, 0, 0.45))):
        rig = empty(name + "_rig", (0, 0, 0), parent)
        hs = mesh_obj(name + "_housing", box((0.118, 0.037, 0.0016), (0.21, 0, zc * 2.0)), M["graphite"], rig, subsurf=0)
        bevel(hs, 0.003, 3)
        p = mesh_obj(name, box((0.110, 0.032, 0.0024), (0.21, 0, zc)), M["plate"], rig, subsurf=0)
        bevel(p, 0.0012, 3)
        plates.append((rig, off))
    # details on the +Y side (faces the camera once the tip points left)
    accent = mesh_obj("accent", loft([(0.055 + 0.05 * t, 0.003, 0.0014, 0, 2 + 2 * math.sin(math.pi * t))
                                      for t in (0, 0.02, 0.1, 0.5, 0.9, 0.98, 1)], n=24), M["chrome"], top, subsurf=1)
    accent.location = (0, 0.0, 0.0175)
    btn = empty("power", (0.034, 0.0155, -0.0098), body)
    cylinder("power_btn", 0.0052, 0.003, M["black2"], btn, (0, 0, 0), (math.pi / 2, 0, 0), sub=1)
    torus("power_led", 0.0036, 0.0005, M["led"], btn, (0, 0.0017, 0), (math.pi / 2, 0, 0), n=32, m=8)
    swivel = cylinder("swivel", 0.0062, 0.026, M["black2"], body, (-0.016, 0, -0.004), (0, math.pi / 2, 0))
    torus("swivel_ring", 0.0064, 0.0008, M["chrome"], body, (-0.004, 0, -0.004), (0, math.pi / 2, 0), n=32, m=8)
    t1 = text("IKONIC", "IKONIC", 0.0125, M["print"], top, (0.205, 0, 0.0178), (0, 0, math.pi), font=FONT_BOLD,
              spacing=1.08, wrap=top)
    t2 = text("PTS", "Pro Titanium Shine 3.0", 0.0042, M["print"], top, (0.205, -0.0095, 0.0177), (0, 0, math.pi),
              font=FONT_REG, wrap=top)
    return {"body": body, "low": low, "top": top, "hinge": hinge, "plates": plates, "accent": accent, "btn": btn,
            "texts": [t1, t2], "tip": (0.288, 0, 0)}


# ---------------------------------------------------------------- staging: cameras, lights, viewport props

def stage(s, M, root):
    cam = bpy.data.objects.new("cam_final", bpy.data.cameras.new("cam_final"))
    cam.data.lens = 82
    link(cam)
    cam.location = (0.0, -1.12, 0.10)
    aim(cam, (0, 0, 0))
    clay = bpy.data.objects.new("cam_clay", bpy.data.cameras.new("cam_clay"))
    clay.data.lens = 42
    link(clay)
    clay.location = (0.62, -1.22, 0.50)
    aim(clay, (0.02, 0, -0.05))
    for name, loc, size, energy, shape, rot in (
            ("key", (-0.75, -0.55, 0.85), (0.35, 1.5), 140, "RECTANGLE", None),
            ("rim", (0.85, 0.75, 0.35), (0.4, 1.6), 380, "RECTANGLE", None),
            ("top", (0.0, -0.1, 1.0), (1.8, 0.12), 110, "RECTANGLE", None),
            ("fill", (0.2, -1.3, -0.3), (1.5, 1.5), 8, "SQUARE", None)):
        L = bpy.data.lights.new(name, "AREA")
        L.shape = shape
        L.size, L.size_y = size
        L.energy = energy
        o = link(bpy.data.objects.new(name, L))
        o.location = loc
        aim(o, (0, 0, 0))
    w = bpy.data.worlds.new("world")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.06, 0.063, 0.07, 1)
    bg.inputs["Strength"].default_value = 0.3
    w.color = (0.040, 0.040, 0.042)         # Workbench background: Blender's viewport grey
    # viewport-only props: grid floor, axes, rig gizmo rings and the long control line
    clay_only = []
    g = bmesh.new()
    for i in range(-15, 16):
        for a in ("x", "y"):
            c = i * 0.1
            if a == "x":
                g2 = box((3.0, 0.0016, 0.0005), (0, c, 0))
            else:
                g2 = box((0.0016, 3.0, 0.0005), (c, 0, 0))
            me = bpy.data.meshes.new("tmp"); g2.to_mesh(me); g2.free(); g.from_mesh(me); bpy.data.meshes.remove(me)
    grid = mesh_obj("grid", g, M["grid"], None, subsurf=0, smooth=False)
    grid.location = (0, 0, -0.26)
    clay_only.append(grid)
    for name, dims, m in (("x_axis", (3.0, 0.004, 0.0008), "xaxis"), ("y_axis", (0.004, 3.0, 0.0008), "yaxis")):
        o = mesh_obj(name, box(dims), M[m], None, subsurf=0, smooth=False)
        o.location = (0, 0, -0.2595)
        clay_only.append(o)
    rig = empty("rig_ctrl", (0.11, 0, 0.0), root)
    for rot in ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0)):
        clay_only.append(torus("gizmo", 0.055, 0.0009, M["gizmo"], rig, (0, 0, 0), rot, n=64, m=6))
    line = cylinder("ctrl_line", 0.0009, 1.4, M["axisline"], root, (0, 0, 0), (0, math.pi / 2, 0), segs=8, sub=0)
    clay_only.append(line)
    return cam, clay, clay_only


def aim(o, target):
    from mathutils import Vector
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- animation

def animate_dryer(P, root, M):
    base = (0.0, 0.0, 0.0)
    # float in at a 3/4 rear angle, whip a full turn, settle nozzle-left facing slightly to camera
    key(root, "location", 1, (0.02, 0, -0.005), "BEZIER")
    key(root, "location", f(1.8), (0.0, 0, 0.0))
    key(root, "location", f(3.2), (0.0, 0, 0.0))
    key(root, "location", f(ANIM_END), (0.02, -0.10, 0.0))
    key(root, "rotation_euler", 1, (0.10, 0.0, 1.05), "BEZIER")
    key(root, "rotation_euler", f(1.8), (0.05, 0.0, 0.80), "EXPO", "EASE_IN_OUT")
    key(root, "rotation_euler", f(2.6), (0.30, 0.0, 0.80 + 2 * math.pi), "BACK", "EASE_OUT")
    key(root, "rotation_euler", f(3.25), (0.06, 0.0, 0.34 + 2 * math.pi), "BEZIER")
    key(root, "rotation_euler", f(ANIM_END), (0.04, 0.0, 0.22 + 2 * math.pi))
    fly_in(P["handle"], (0, 0, -0.42), 0.45, 0.85)
    fly_in(P["rear"], (0.55, 0, 0), 0.85, 1.25)
    cu = P["trim"].data
    key(None, "bevel_factor_end", 1, 0.0, "CONSTANT", data=cu)
    key(None, "bevel_factor_end", f(1.2), 0.0, "EXPO", "EASE_OUT", data=cu)
    key(None, "bevel_factor_end", f(1.65), 1.0, data=cu)
    for t in P["texts"]:
        pop_in(t, 1.45, 1.75)
    fly_in(P["nozzle"], (-0.55, 0, 0), 2.55, 3.0, rot_from=(math.pi * 1.5, 0, 0))


def animate_straightener(P, root, M):
    R0 = math.pi
    key(root, "location", 1, (-0.02, 0, -0.01))
    key(root, "location", f(1.8), (0.0, 0, 0.0))
    key(root, "location", f(ANIM_END), (0.0, -0.11, 0.0))
    key(root, "rotation_euler", 1, (-0.25, 0.10, R0 + 0.55), "BEZIER")
    key(root, "rotation_euler", f(1.8), (-0.35, 0.05, R0 + 0.40), "EXPO", "EASE_IN_OUT")
    key(root, "rotation_euler", f(2.6), (-0.55 - 2 * math.pi, 0.0, R0 + 0.22), "BACK", "EASE_OUT")
    key(root, "rotation_euler", f(3.3), (-0.62 - 2 * math.pi, 0.0, R0 + 0.16), "BEZIER")
    key(root, "rotation_euler", f(ANIM_END), (-0.70 - 2 * math.pi, 0.0, R0 + 0.10))
    h = P["hinge"]
    key(h, "rotation_euler", 1, (0, 0, 0), "BEZIER")
    key(h, "rotation_euler", f(0.45), (0, 0, 0), "BACK", "EASE_OUT")
    key(h, "rotation_euler", f(0.85), (0, math.radians(-24), 0), "BEZIER")
    key(h, "rotation_euler", f(3.35), (0, math.radians(-24), 0), "EXPO", "EASE_IN")
    key(h, "rotation_euler", f(3.6), (0, 0, 0))
    (rl, ol), (rt, ot) = P["plates"]
    fly_in(rl, ol, 0.85, 1.2)
    fly_in(rt, ot, 1.05, 1.4)
    pop_in(P["accent"], 1.4, 1.65)
    for t in P["texts"]:
        pop_in(t, 1.5, 1.8)
    key_input(M["plate"], "Emission Strength", 1, 0.0)
    key_input(M["plate"], "Emission Strength", f(2.65), 0.0)
    key_input(M["plate"], "Emission Strength", f(3.3), 7.0)
    key_input(M["plate"], "Emission Strength", f(ANIM_END), 4.0)
    key_input(M["led"], "Emission Strength", 1, 0.0, "CONSTANT")
    key_input(M["led"], "Emission Strength", f(2.6), 12.0, "CONSTANT")


def add_beam(product, P, root):
    if product == "dryer":
        o, m = beam("air_beam", 1.2, 0.009, 0.16, P["body"], P["nozzle_tip"], (0, 0, math.pi))
        t0, t1 = 3.55, 4.55
    else:
        tip = P["tip"]
        o, m = beam("heat_streak", 1.1, 0.0016, 0.05, P["body"], (tip[0] - 0.01, 0, 0), (0, 0, 0),
                    color=(1.0, 0.72, 0.45))
        t0, t1 = 3.6, 4.55
    key(o, "scale", 1, (0.001, 1, 1), "CONSTANT")
    key(o, "scale", f(t0), (0.001, 1, 1), "EXPO", "EASE_IN")
    key(o, "scale", f(t1), (1, 1, 1))
    g = m.node_tree.nodes["gain"].inputs[1]
    g.default_value = 0.0
    g.keyframe_insert("default_value", frame=f(t0))
    g.default_value = 1.4
    g.keyframe_insert("default_value", frame=f(t1))
    return o


# ---------------------------------------------------------------- build + render

def build(product):
    s = reset()
    M = materials()
    root = empty("PRODUCT")
    P = dryer(M, root) if product == "dryer" else straightener(M, root)
    cam, clay_cam, clay_only = stage(s, M, root)
    (animate_dryer if product == "dryer" else animate_straightener)(P, root, M)
    beam_obj = add_beam(product, P, root)
    return s, cam, clay_cam, clay_only, [beam_obj], root


def setup_pass(s, which, cam, clay_cam, clay_only, final_only, samples):
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
    s.render.image_settings.file_format = "PNG"
    for o in clay_only:
        o.hide_render = which != "clay"
    for o in final_only:
        o.hide_render = which == "clay"
    if which == "clay":
        s.camera = clay_cam
        s.render.engine = "BLENDER_WORKBENCH"
        sh = s.display.shading
        sh.light, sh.color_type = "STUDIO", "MATERIAL"
        sh.show_specular_highlight = True
        sh.show_cavity = True
        sh.cavity_type = "BOTH"
        s.display.render_aa = "8"
        s.render.film_transparent = False
        s.render.image_settings.color_mode = "RGB"
        s.view_settings.view_transform = "Standard"
    else:
        s.camera = cam
        s.render.engine = "BLENDER_EEVEE"
        s.eevee.taa_render_samples = samples
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = 0.5
        s.render.film_transparent = True
        s.render.image_settings.color_mode = "RGBA"
        s.view_settings.view_transform = "AgX"
        try:
            s.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass


def curves(s, root, out):
    """Every object F-curve sampled per frame, for the graph-editor panel."""
    data = []
    for o in s.objects:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        for fc in cb.fcurves:
            vals = [fc.evaluate(fr) for fr in range(s.frame_start, s.frame_end + 1)]
            if max(vals) - min(vals) < 1e-6:
                continue
            data.append({"obj": o.name, "path": fc.data_path, "index": fc.array_index, "values": vals,
                         "keys": [kp.co.x for kp in fc.keyframe_points]})
    json.dump({"frame_start": s.frame_start, "frame_end": s.frame_end, "fps": FPS, "anim_end": f(ANIM_END),
               "curves": data}, open(os.path.join(out, "curves.json"), "w"))
    print("curves", len(data))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("product", choices=("dryer", "straightener"))
    ap.add_argument("out")
    ap.add_argument("--pass", dest="which", default="still", choices=("clay", "final", "curves", "still"))
    ap.add_argument("--frames", default=None)
    ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    s, cam, clay_cam, clay_only, final_only, root = build(a.product)
    if a.which == "curves":
        curves(s, root, a.out)
        return
    if a.which == "still":
        fr = int(a.frames or 60)
        s.frame_set(fr)
        for which in ("clay", "final"):
            setup_pass(s, which, cam, clay_cam, clay_only, final_only, a.samples)
            s.render.filepath = os.path.join(a.out, f"still_{which}_{fr:04d}.png")
            bpy.ops.render.render(write_still=True)
        return
    lo, hi = (int(x) for x in (a.frames or f"1-{f(ANIM_END)}").split("-"))
    setup_pass(s, a.which, cam, clay_cam, clay_only, final_only, a.samples)
    s.frame_start, s.frame_end = lo, hi
    s.render.filepath = os.path.join(a.out, a.which, "####")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
