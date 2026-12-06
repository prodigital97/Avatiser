"""IKONIC Pro Titanium Shine 3.0 straightener, rebuilt to the proportions measured off the v3 film (frame 12, the
side profile, and frame 340, the hero three-quarter). Clay-viewport accuracy: silhouette, plates, the two silver
stripes, the slider, the power hub, swivel and the top-of-arm wordmark.

Frame: root at the hinge end of the lower arm (x = 0), arms run to -X (tip at x = -0.285), plates meet at z = 0
when closed, Y across the width; the button side is -Y. The upper arm hangs off `upper` (a hinge empty at
(-0.02, 0, 0.002)); its local Y rotation in degrees opens it (positive = open).
"""
import math

import bpy  # noqa: I001
import bmesh  # noqa: F401  (imported after bpy on purpose)

import dryer_rig as R

TIP = -0.285
HINGE = (-0.02, 0.0, 0.002)

# (x, half width, half thickness) of one arm; the tip is a rounded rectangle, the waist tapers to the hub
ARM = [(-0.2850, 0.010, 0.0035), (-0.2838, 0.016, 0.0058), (-0.2810, 0.0205, 0.0075), (-0.2760, 0.0232, 0.0085),
       (-0.2650, 0.0240, 0.0088), (-0.1500, 0.0240, 0.0088), (-0.1200, 0.0225, 0.0088), (-0.0850, 0.0195, 0.0090),
       (-0.0500, 0.0172, 0.0094), (-0.0200, 0.0165, 0.0098), (-0.0040, 0.0160, 0.0098), (0.0000, 0.0140, 0.0080)]

ANCHORS = {
    "root": (0, 0, 0), "origin": (0, 0, 0), "tip": (TIP, 0, 0), "mid": (-0.14, 0, 0),
    "plate": (-0.2155, 0, 0), "plate_near": (-0.2155, -0.019, 0), "logo": (-0.232, 0, 0.018),
    "button": (-0.031, -0.018, -0.004), "slider": (-0.083, -0.017, -0.0055), "swivel": (0.012, 0, 0),
    "stripe_up": (-0.086, -0.022, 0.012), "stripe_low": (-0.105, -0.019, -0.0055),
}


def arm(name, m, parent, up):
    s = 1 if up else -1
    rings = [(x, hw, ht, 0.0, s * (ht + 0.0012), 3.2) for x, hw, ht in ARM]
    o = R.mesh_obj(name, R.loft(rings, n=56), m, parent)
    return o


def build(font_bold, font_reg, parent=None):
    body = R.mat("iron_body")
    metal = R.mat("iron_plate", clay=(0.86, 0.87, 0.88, 1), base=(0.8, 0.8, 0.8), rough=0.15, metal=1.0)
    trim = R.mat("iron_trim", clay=(0.92, 0.93, 0.95, 1), base=(0.9, 0.9, 0.9), rough=0.1, metal=1.0)
    ink = R.mat("iron_ink", clay=(0.95, 0.96, 0.97, 1), base=(0.9, 0.9, 0.9))
    root = R.empty("iron", parent=parent)
    # lower arm, plate, bezel, side stripe and slider, power hub
    arm("iron_lower", body, root, up=False)
    R.box("iron_bezel_L", (0.131, 0.043, 0.0016), body, root, loc=(-0.2155, 0, -0.0016), bevel=0.0006)
    R.box("plate_L", (0.125, 0.038, 0.0024), metal, root, loc=(-0.2155, 0, -0.0012), bevel=0.0005)
    R.curve("stripe_low", [(-0.137, -0.0196, -0.0056), (-0.074, -0.0178, -0.0056)], 0.0021, trim, root)
    R.box("slider", (0.008, 0.002, 0.0034), trim, root, loc=(-0.083, -0.0178, -0.0056), bevel=0.0007)
    R.cyl("hub", 0.0122, 0.035, body, root, loc=(-0.031, 0, -0.0045), rot=(math.pi / 2, 0, 0))
    R.cyl("button", 0.0085, 0.0012, body, root, loc=(-0.031, -0.0178, -0.0045), rot=(math.pi / 2, 0, 0))
    R.torus("button_ring", 0.0086, 0.0005, trim, root, loc=(-0.031, -0.0181, -0.0045), rot=(math.pi / 2, 0, 0))
    R.text("onoff", "ON/O", 0.0028, ink, root, (-0.071, -0.0185, -0.0032), (math.pi / 2, math.pi / 2, 0), font_reg)
    # swivel, chrome ring, cord
    R.cyl("swivel", 0.0088, 0.022, body, root, loc=(0.010, 0, -0.002), rot=(0, math.pi / 2, 0))
    R.torus("swivel_ring", 0.0089, 0.0011, trim, root, loc=(0.006, 0, -0.002), rot=(0, math.pi / 2, 0))
    R.cyl("strain", 0.0045, 0.03, body, root, loc=(0.032, 0, -0.008), rot=(0, math.radians(60), 0))
    R.curve("cord", [(0.044, 0, -0.015), (0.05, 0, -0.04), (0.045, 0.01, -0.09), (0.03, 0.02, -0.16)], 0.0028,
            body, root, kind="NURBS")
    # upper arm on its hinge
    up = R.empty("upper", loc=HINGE, parent=root)
    hx, _, hz = HINGE
    a = arm("iron_upper", body, up, up=True)
    a.location = (-hx, 0, -hz)
    for n, dims, z, mm in (("iron_bezel_U", (0.131, 0.043, 0.0016), 0.0016, body),
                           ("plate_U", (0.125, 0.038, 0.0024), 0.0012, metal)):
        R.box(n, dims, mm, up, loc=(-0.2155 - hx, 0, z - hz), bevel=0.0006)
    R.curve("stripe_up", [(-0.139 - hx, -0.0215, 0.0125 - hz), (-0.033 - hx, -0.0158, 0.0135 - hz)], 0.0022,
            trim, up)
    top = 2 * 0.0088 + 0.0012 + 0.0002 - hz
    R.text("logo", "IKONIC", 0.0115, ink, up, (-0.236 - hx, 0.0035, top), (0, 0, 0), font_bold, spacing=1.05)
    R.text("logo_sub", "Pro Titanium Shine 3.0", 0.0042, ink, up, (-0.229 - hx, -0.0062, top), (0, 0, 0), font_reg)
    return {"root": root, "upper": up}


def heat_disc(name, parent=None):
    """The growing heat bloom on the plate: a flat ring and disc (the clay stand-in for the emissive pass)."""
    m = R.mat("heat_proxy", clay=(0.95, 0.62, 0.30, 1))
    o = R.empty(name, parent=parent)
    R.torus(name + "_ring", 1.0, 0.04, m, o, n=72, k=8)
    return o


def ripples(name, n=5, parent=None):
    """Concentric sound/heat rings behind the arm, as thin wire tori."""
    m = R.mat("ripple_proxy", clay=(0.80, 0.84, 0.88, 1))
    o = R.empty(name, parent=parent)
    for i in range(n):
        R.torus(f"{name}_{i}", 0.4 + 0.25 * i, 0.006, m, o, rot=(math.pi / 2, 0, 0), n=96, k=6)
    return o


def hair_curl(name, n=70, parent=None, seed=3):
    """A ribbon of hair running along +X that ends in a loose spiral curl (the curl-through shot)."""
    import random
    rnd = random.Random(seed)
    m = R.mat("hair_proxy", clay=(0.70, 0.72, 0.74, 1))
    o = R.empty(name, parent=parent)
    cu = bpy.data.curves.new(name + "_strands", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.0006, 1
    for k in range(n):
        dy, dz = (rnd.random() - 0.5) * 0.05, (rnd.random() - 0.5) * 0.012
        sp = cu.splines.new("POLY")
        sp.points.add(59)
        for i, p in enumerate(sp.points):
            t = i / 59
            if t < 0.6:
                x, z = -0.3 + t / 0.6 * 0.3, 0.0
            else:
                a = (t - 0.6) / 0.4 * 1.6 * math.pi
                r = 0.05 * (1 - 0.35 * (t - 0.6) / 0.4)
                x, z = r * math.sin(a), -r * (1 - math.cos(a))
            p.co = (x, dy, z + dz, 1)
    ob = bpy.data.objects.new(name + "_strands", cu)
    ob.data.materials.append(m)
    R.link(ob, o)
    return o


def hair_wrap(name, n=90, parent=None, seed=5):
    """A wide sheet of hair wrapping once around a horizontal axis (the wrap shot)."""
    import random
    rnd = random.Random(seed)
    m = R.mat("hair_proxy", clay=(0.70, 0.72, 0.74, 1))
    o = R.empty(name, parent=parent)
    cu = bpy.data.curves.new(name + "_strands", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.0006, 1
    for k in range(n):
        w = (rnd.random() - 0.5) * 0.08
        sp = cu.splines.new("POLY")
        sp.points.add(63)
        for i, p in enumerate(sp.points):
            a = i / 63 * 1.7 * 2 * math.pi
            r = 0.06 + 0.004 * a
            p.co = (w + 0.012 * a, r * math.cos(a), r * math.sin(a), 1)
    ob = bpy.data.objects.new(name + "_strands", cu)
    ob.data.materials.append(m)
    R.link(ob, o)
    return o


def laser(name, parent=None):
    """The two orange beam lines from the reveal, as long thin rods along +X."""
    m = R.mat("heat_proxy", clay=(0.95, 0.62, 0.30, 1))
    o = R.empty(name, parent=parent)
    for i, y in enumerate((-0.006, 0.006)):
        R.cyl(f"{name}_{i}", 0.0008, 1.2, m, o, loc=(0.6, y, 0), rot=(0, math.pi / 2, 0), segs=8)
    return o
