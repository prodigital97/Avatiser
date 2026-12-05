"""IKONIC Dynamite dryer, rebuilt to the proportions measured from the client's film (v4, frame 225, a near-flat
side view), plus the proxy objects the film's shots need: concentrator, front outlet grille, flared cup
attachment, diffuser, hair strands, smoke domains and a light shaft.

Units are metres. Body axis is X with the nozzle toward -X, handle down (-Z), the IKONIC/DYNAMITE side facing -Y.
x = 0 is the nozzle neck. Measured (barrel max diameter = 0.094 m):
  barrel 0.279 long, neck r 0.035, max r 0.047 at ~60-85% of its length, rear rim r 0.041
  concentrator 0.081 long, round at the neck to a tall thin slot (0.10 tall, 0.014 wide)
  handle centred 0.186 behind the neck, 0.27 from the axis to the strain relief, leaning ~7 deg toward the nozzle
  copper racetrack from x 0.122 to the rear rim, +-0.0165 about the axis, crossing the grille face
"""
import math

import bpy  # noqa: I001
import bmesh

BLUE = (0.36, 0.58, 0.76, 1)


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    o.location, o.rotation_euler = loc, rot
    return link(o, parent)


def mat(name, clay=BLUE, base=(0.01, 0.01, 0.011), rough=0.4, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = clay
    return m


def mesh_obj(name, bm, m, parent=None, sub=1, smooth=True):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    me.materials.append(m)
    if sub:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = s.render_levels = sub
    return link(o, parent)


def loft(rings, n=48, cap=True, axis="x"):
    """rings: [(a, half_u, half_v, off_u, off_v, p)]: superellipse sections along `axis`.
    axis x: section in (y, z); axis z: section in (x, y)."""
    bm = bmesh.new()
    loops = []
    for a, hu, hv, ou, ov, p in rings:
        ring = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            u = ou + hu * math.copysign(abs(c) ** (2 / p), c)
            v = ov + hv * math.copysign(abs(s) ** (2 / p), s)
            ring.append(bm.verts.new((a, u, v) if axis == "x" else (u, v, a)))
        loops.append(ring)
    for r0, r1 in zip(loops, loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap:
        for ring in (loops[0], loops[-1]):
            c = bm.verts.new(tuple(sum(v.co[k] for v in ring) / n for k in range(3)))
            for i in range(n):
                bm.faces.new((ring[i], ring[(i + 1) % n], c))
    return bm


def torus(name, R, r, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), n=64, k=10):
    bm = bmesh.new()
    rings = []
    for i in range(n):
        u = 2 * math.pi * i / n
        ring = [bm.verts.new(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
                for v in (2 * math.pi * j / k for j in range(k))]
        rings.append(ring)
    for i in range(n):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(k):
            bm.faces.new((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]))
    o = mesh_obj(name, bm, m, parent, sub=0)
    o.location, o.rotation_euler = loc, rot
    return o


def cyl(name, r, depth, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), segs=48, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    o = mesh_obj(name, bm, m, parent, sub=0)
    o.location, o.rotation_euler = loc, rot
    return o


def box(name, dims, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = (v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2])
    o = mesh_obj(name, bm, m, parent, sub=0)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "NONE"
    return o


def curve(name, pts, radius, m, parent, cyclic=False, kind="POLY"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radius, 3
    cu.use_fill_caps = True
    sp = cu.splines.new(kind)
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(m)
    return link(o, parent)


def text(name, body, size, m, parent, loc, rot, font, spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size, cu.space_character = size, spacing
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = 0.0004
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    return link(o, parent)


# ---------------------------------------------------------------- barrel profile

PROFILE = [(0.000, 0.0350), (0.012, 0.0358), (0.033, 0.0365), (0.074, 0.0395), (0.115, 0.0428), (0.157, 0.0452),
           (0.206, 0.0470), (0.247, 0.0462), (0.262, 0.0440), (0.272, 0.0415), (0.279, 0.0380)]


def r_at(x):
    for (x0, r0), (x1, r1) in zip(PROFILE, PROFILE[1:]):
        if x0 <= x <= x1:
            return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    return PROFILE[0][1] if x < 0 else PROFILE[-1][1]


def build(font_bold, font_reg, parent=None):
    """Returns a dict of the rig's named parts. `dryer` is the root (origin on the axis above the handle)."""
    M = {
        "body": mat("dryer_body"),
        "copper": mat("dryer_copper", base=(0.8, 0.4, 0.26), rough=0.3, metal=1.0, clay=(0.52, 0.66, 0.78, 1)),
        "grille": mat("dryer_grille", clay=(0.30, 0.48, 0.64, 1)),
        "print": mat("dryer_print", clay=(0.50, 0.68, 0.82, 1)),
    }
    root = empty("dryer", (0, 0, 0), parent)
    body = empty("dryer_body", (-0.186, 0, 0), root)          # neck at x = -0.186 from the root
    mesh_obj("barrel", loft([(x, r, r, 0, 0, 2) for x, r in PROFILE]), M["body"], body)
    torus("seam", 0.0471, 0.0004, M["body"], body, (0.206, 0, 0), (0, math.pi / 2, 0), k=6)
    torus("neck_collar", 0.0362, 0.0022, M["body"], body, (0.006, 0, 0), (0, math.pi / 2, 0))
    rear = empty("rear_grille", (0, 0, 0), body)
    cyl("grille_face", 0.0372, 0.006, M["grille"], rear, (0.279, 0, 0), (0, math.pi / 2, 0))
    torus("grille_rim", 0.0385, 0.0025, M["body"], rear, (0.2795, 0, 0), (0, math.pi / 2, 0))
    # copper loop: along both sides at z = +-hh, rounded front ends, chords across the grille face
    hh, x0 = 0.0165, 0.122
    for side in (-1, 1):
        pts = []
        for i in range(30):
            x = 0.276 - (0.276 - x0) * i / 29
            pts.append((x, side * math.sqrt(max(r_at(x) ** 2 - hh * hh, 1e-8)) + side * 0.0007, hh))
        for i in range(1, 16):
            a = math.pi / 2 + math.pi * i / 16
            x, z = x0 + hh * math.cos(a) * 0.9, hh * math.sin(a)
            pts.append((x, side * math.sqrt(max(r_at(x) ** 2 - z * z, 1e-8)) + side * 0.0007, z))
        for i in range(30):
            x = x0 + (0.276 - x0) * i / 29
            pts.append((x, side * math.sqrt(max(r_at(x) ** 2 - hh * hh, 1e-8)) + side * 0.0007, -hh))
        curve(f"trim_{'L' if side < 0 else 'R'}", pts, 0.0011, M["copper"], body)
    for z in (hh, -hh):
        w = math.sqrt(0.0375 ** 2 - z * z)
        curve("trim_chord", [(0.2835, -w, z), (0.2835, w, z)], 0.0012, M["copper"], body)
    text("logo", "IKONIC", 0.0135, M["print"], body, (0.074, -r_at(0.074) - 0.0003, 0.002), (math.pi / 2, 0, 0),
         font_bold, 1.05)
    text("logo_sub", "PROFESSIONAL", 0.0028, M["print"], body, (0.079, -r_at(0.079) - 0.0003, -0.0075),
         (math.pi / 2, 0, 0), font_reg, 1.2)
    text("model", "DYNAMITE", 0.0098, M["print"], body, (0.193, -r_at(0.193) - 0.0003, -0.001), (math.pi / 2, 0, 0),
         font_reg, 1.15)
    text("model_R", "DYNAMITE", 0.0098, M["print"], body, (0.193, r_at(0.193) + 0.0003, -0.001), (math.pi / 2, 0, math.pi),
         font_reg, 1.15)
    # concentrator: round at the neck to a tall thin slot
    noz = empty("concentrator", (0, 0, 0), body)
    rings = []
    for k in range(10):
        t = k / 9
        rings.append((-0.002 - 0.079 * t, 0.034 + (0.007 - 0.034) * t ** 0.8, 0.034 + (0.051 - 0.034) * t ** 1.4,
                      0, 0, 2 + 6 * t))
    n = mesh_obj("concentrator_shell", loft(rings, cap=False), M["body"], noz, sub=0)
    s = n.modifiers.new("thick", "SOLIDIFY"); s.thickness = 0.0018
    s2 = n.modifiers.new("sub", "SUBSURF"); s2.levels = s2.render_levels = 1
    # front outlet (seen when the concentrator is off)
    outlet = empty("outlet", (0, 0, 0), body)
    torus("outlet_ring", 0.031, 0.0022, M["body"], outlet, (-0.004, 0, 0), (0, math.pi / 2, 0))
    cyl("outlet_hub", 0.006, 0.006, M["grille"], outlet, (-0.003, 0, 0), (0, math.pi / 2, 0), segs=24)
    for i in range(8):
        a = 2 * math.pi * i / 8
        box(f"spoke_{i}", (0.0014, 0.0016, 0.026), M["grille"], outlet,
            (-0.003, 0.016 * math.sin(a), 0.016 * math.cos(a)), (a, 0, 0))
    # handle: lofted along -Z, leaning toward the nozzle, flaring at the base
    hnd = empty("handle", (0, 0, 0), root)
    secs = []
    for k in range(12):
        t = k / 11
        z = -0.02 - 0.25 * t
        hx = 0.028 - 0.010 * math.sin(min(t, 0.7) / 0.7 * math.pi / 2) + 0.004 * max(0, t - 0.8) / 0.2
        hy = 0.020 - 0.003 * t
        ox = -0.030 * t - 0.01 * math.sin(math.pi * t)
        secs.append((z, hx, hy, ox, 0, 3.0))
    mesh_obj("grip", loft(secs, axis="z"), M["body"], hnd, sub=2)
    for i, z in enumerate((-0.085, -0.118, -0.150)):
        t = (-z - 0.02) / 0.25
        ox = -0.030 * t - 0.01 * math.sin(math.pi * t) - (0.028 - 0.010 * math.sin(min(t, 0.7) / 0.7 * math.pi / 2))
        box(f"button_{i}", (0.006, 0.012, 0.016), M["grille"], hnd, (ox - 0.001, 0, z), bevel=0.0015)
    for i, z in enumerate((-0.105, -0.128)):
        box(f"chevron_{i}", (0.040, 0.0012, 0.0045), M["copper"], hnd, (-0.006 - 0.03 * (-z - 0.02) / 0.25, -0.0177, z),
            (0, math.radians(-24), 0))
    for i in range(5):
        torus(f"relief_{i}", 0.0095 - i * 0.0008, 0.0016, M["body"], hnd, (-0.033, 0, -0.272 - i * 0.008))
    torus("hang_loop", 0.011, 0.0018, M["body"], hnd, (-0.052, 0, -0.262), (math.pi / 2, 0, 0))
    curve("cord", [(-0.033, 0, -0.30), (-0.033, 0, -0.36), (-0.02, 0.02, -0.45), (0.03, 0.05, -0.6)], 0.004,
          M["body"], hnd, kind="POLY")
    return {"root": root, "body": body, "concentrator": noz, "outlet": outlet, "rear": rear, "handle": hnd, "M": M}


# ---------------------------------------------------------------- proxies for the other shots

def cup_attachment(name, parent=None):
    """The flared cup-shaped attachment from the hair shot: a short neck flaring to a wide rim, hollow."""
    m = mat("attach_body")
    o = empty(name, (0, 0, 0), parent)
    rings = [(0.0, 0.026, 0.026, 0, 0, 2), (0.03, 0.028, 0.028, 0, 0, 2), (0.05, 0.034, 0.034, 0, 0, 2),
             (0.075, 0.050, 0.050, 0, 0, 2), (0.09, 0.060, 0.060, 0, 0, 2)]
    sh = mesh_obj(name + "_shell", loft(rings, cap=False), m, o, sub=0)
    s = sh.modifiers.new("thick", "SOLIDIFY"); s.thickness = 0.003
    s2 = sh.modifiers.new("sub", "SUBSURF"); s2.levels = s2.render_levels = 1
    return o


def diffuser(name, parent=None):
    m = mat("attach_body")
    o = empty(name, (0, 0, 0), parent)
    rings = [(0.0, 0.028, 0.028, 0, 0, 2), (0.02, 0.034, 0.034, 0, 0, 2), (0.045, 0.055, 0.055, 0, 0, 2),
             (0.06, 0.062, 0.062, 0, 0, 2)]
    mesh_obj(name + "_bowl", loft(rings, cap=True), m, o, sub=1)
    for i in range(9):
        a = 2 * math.pi * i / 9
        cyl(f"{name}_prong{i}", 0.003, 0.022, m, o, (0.07, 0.035 * math.cos(a), 0.035 * math.sin(a)),
            (0, math.pi / 2, 0), segs=12, r2=0.0018)
    return o


def hair(name, n, length, spread, parent=None, bend=0.0, seed=1):
    """A ribbon of hair as a bundle of thin strands along +X, bending in Z by `bend` at the tip."""
    import random
    rnd = random.Random(seed)
    m = mat("hair_proxy", clay=(0.70, 0.72, 0.74, 1))
    o = empty(name, (0, 0, 0), parent)
    cu = bpy.data.curves.new(name + "_strands", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.0005, 1
    for s in range(n):
        y0 = (rnd.random() - 0.5) * spread
        z0 = (rnd.random() - 0.5) * spread * 0.25
        sp = cu.splines.new("POLY")
        sp.points.add(11)
        for i, p in enumerate(sp.points):
            t = i / 11
            p.co = (length * t, y0 * (1 - 0.4 * t), z0 + bend * t * t + (rnd.random() - 0.5) * 0.002, 1)
    ob = bpy.data.objects.new(name + "_strands", cu)
    ob.data.materials.append(m)
    link(ob, o)
    return o


def wire_box(name, dims, parent=None, loc=(0, 0, 0)):
    """Smoke/volume domain shown as a wireframe box, as in the viewport."""
    m = mat("domain_wire", clay=(0.85, 0.85, 0.85, 1))
    o = box(name, dims, m, parent, loc)
    w = o.modifiers.new("wire", "WIREFRAME")
    w.thickness = 0.0012
    return o


def wire_cone(name, r_top, r_bot, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    m = mat("light_wire", clay=(0.95, 0.85, 0.35, 1))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=r_bot, radius2=r_top, depth=h)
    o = mesh_obj(name, bm, m, parent, sub=0, smooth=False)
    w = o.modifiers.new("wire", "WIREFRAME")
    w.thickness = 0.002
    o.location, o.rotation_euler = loc, rot
    return o
