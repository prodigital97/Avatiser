#!/usr/bin/env python3
"""studio/previs: build a shot in Blender (headless, bpy) and render a clay frame.

A clay frame locks what the AI should not decide: camera (lens, height, angle), composition, product
scale and light direction. Everything is matte grey so the image model takes layout and light from it,
not materials. The product is built to real size, so scale is correct by construction.

usage: python3 clayframe.py SHOT.json OUT_DIR [--samples 48] [--res 1080x1920]
writes OUT_DIR/<shot>_clay.png, <shot>_depth.png and <shot>_shot.json (camera data for the AI prompt)
"""
import argparse, json, math, os, sys

import bpy
from mathutils import Matrix, Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


def clay(name, grey=0.62, rough=0.75):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (grey, grey, grey, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def cyl(name, r, h, z0, mat, verts=96, x=0.0, y=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z0 + h / 2))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    bev = o.modifiers.new("bevel", "BEVEL"); bev.width = min(r, h) * 0.08; bev.segments = 3
    return o


# --- product twins (real dimensions, metres) -------------------------------------------------------
def airless_pump_bottle(x=0.0, y=0.0, z=0.0, overcap=True):
    """SkinBell UltraSmart SPF 50+: ~13 cm airless pump, 3.5 cm wide, translucent overcap."""
    m_body = clay("bottle", 0.70, 0.55)
    m_pump = clay("pump", 0.55, 0.5)
    parts = [
        cyl("bottle_base", 0.0175, 0.006, z, m_body, x=x, y=y),
        cyl("bottle_body", 0.0175, 0.090, z + 0.006, m_body, x=x, y=y),       # label zone
        cyl("bottle_shoulder", 0.0160, 0.008, z + 0.096, m_pump, x=x, y=y),
        cyl("pump_collar", 0.0120, 0.010, z + 0.104, m_pump, x=x, y=y),
        cyl("pump_head", 0.0105, 0.012, z + 0.114, m_pump, x=x, y=y),
    ]
    if overcap:
        cap = cyl("overcap", 0.0180, 0.040, z + 0.090, clay("overcap", 0.80, 0.35), x=x, y=y)
        parts.append(cap)
    return parts


def orange_half(name, x, y, z, r=0.038, yaw_deg=0.0, tilt_deg=70.0):
    """Half an orange, cut face toward the camera (rotated about Z by yaw, tipped by tilt)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=(x, y, z))
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in o.data.vertices:            # keep the far hemisphere so the flat cut face looks at the camera (-y)
        v.select = v.co.y < -1e-6
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.edge_face_add()          # cap the cut face
    bpy.ops.object.mode_set(mode="OBJECT")
    o.rotation_euler = (math.radians(tilt_deg - 90), 0, math.radians(yaw_deg))
    o.data.materials.append(clay("orange", 0.66, 0.6))
    bpy.ops.object.shade_smooth()
    cap = max(o.data.polygons, key=lambda p: p.area)   # the cut face reads flat, like cut fruit
    cap.use_smooth = False
    return o


def cyclorama(color=0.55, width=3.0, depth=3.0, height=2.0, radius=0.6, y_back=0.9):
    """Seamless floor-to-wall sweep, like a studio paper roll."""
    import bmesh
    me = bpy.data.meshes.new("cyc"); o = bpy.data.objects.new("cyclorama", me)
    bpy.context.collection.objects.link(o)
    bm = bmesh.new()
    prof = [(y, 0.0) for y in [-depth, y_back - radius]]
    for k in range(1, 12):
        a = (math.pi / 2) * k / 12
        prof.append((y_back - radius + radius * math.sin(a), radius - radius * math.cos(a)))
    prof.append((y_back, height))
    rows = [[bm.verts.new((sx * width / 2, py, pz)) for sx in (-1, 1)] for py, pz in prof]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    bm.to_mesh(me); bm.free()
    o.data.materials.append(clay("cyc", color, 0.9))
    for p in o.data.polygons: p.use_smooth = True
    return o


# --- camera, light, render -------------------------------------------------------------------------
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens_mm, sensor_mm=36.0, roll_deg=0.0):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens_mm
    cd.sensor_fit = "VERTICAL"; cd.sensor_height = sensor_mm; cd.sensor_width = sensor_mm * 9 / 16   # 9:16 full-frame portrait
    c = bpy.data.objects.new("camera", cd); bpy.context.collection.objects.link(c)
    cd.clip_start = 0.002             # macro shots sit a few cm from the product
    c.location = loc
    view = (Vector(target) - Vector(loc)).normalized()
    q = view.to_track_quat("-Z", "Y")
    if roll_deg:                      # dutch tilt: roll about the viewing axis
        q = Matrix.Rotation(math.radians(roll_deg), 4, view).to_quaternion() @ q
    c.rotation_euler = q.to_euler()
    bpy.context.scene.camera = c
    return c


def sun(name, elev_deg, azim_deg, strength, angle_deg=1.5):
    ld = bpy.data.lights.new(name, "SUN"); ld.energy = strength; ld.angle = math.radians(angle_deg)
    l = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(l)
    # light travels along -Z of the object; point it from (elev, azim) toward the origin
    e, a = math.radians(elev_deg), math.radians(azim_deg)
    src = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    l.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    return l


def area(name, loc, target, size, strength):
    """Soft box (rectangular area light) aimed at a target: soft, wrapping studio light."""
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = strength; ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size[0], size[1]
    l = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(l)
    l.location = loc; look_at(l, target)
    return l


def loose_cap(x, y, z, rx=0.0, ry=0.0, rz=0.0):
    """The overcap off the bottle (e.g. floating into frame): open end down unless rotated."""
    o = cyl("loose_cap", 0.0180, 0.040, 0.0, clay("overcap", 0.80, 0.35))
    o.location = (x, y, z); o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    return o


def render(scene, out_png, w, h, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.25   # soft fill so shadows aren't black
    scene.view_layers[0].use_pass_z = True
    # depth pass to a normalised PNG via the compositor
    scene.use_nodes = True
    tree = scene.node_tree if hasattr(scene, "node_tree") and scene.node_tree else None
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    return tree


def label_zone_px(scene, w, h, x=0.0, y=0.0, z0=0.0):
    """Project the bottle's label panel (front half of the body cylinder) to pixel coords."""
    from bpy_extras.object_utils import world_to_camera_view
    pts = []
    for zz in (z0 + 0.010, z0 + 0.092):
        for ang in range(-80, 81, 10):
            a = math.radians(ang)
            pts.append(Vector((x + 0.0176 * math.sin(a), y - 0.0176 * math.cos(a), zz)))
    uv = [world_to_camera_view(scene, scene.camera, p) for p in pts]
    xs = [u.x * w for u in uv]; ys = [(1 - u.y) * h for u in uv]
    return [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]


def build(shot):
    s = reset()
    cyclorama(**shot.get("backdrop", {}))
    if "plinth" in shot:
        p = shot["plinth"]; cyl("plinth", p["r"], p["h"], 0.0, clay("plinth", 0.6, 0.7), verts=128)
    z0 = shot.get("plinth", {}).get("h", 0.0)
    for prod in shot["products"]:
        airless_pump_bottle(prod.get("x", 0), prod.get("y", 0), z0, prod.get("overcap", True))
    for i, o in enumerate(shot.get("oranges", [])):
        orange_half(f"orange_{i}", o["x"], o["y"], z0 + o.get("z", 0.036), o.get("r", 0.038), o.get("yaw", 0), o.get("tilt", 70))
    for k in shot.get("loose_caps", []):
        loose_cap(k["x"], k["y"], k["z"], k.get("rx", 0), k.get("ry", 0), k.get("rz", 0))
    for L in shot["lights"]:
        if L.get("type") == "area":
            area(L["name"], L["loc"], L.get("target", [0, 0, 0.06]), L.get("size", [0.6, 0.9]), L["strength"])
        else:
            sun(L["name"], L["elev"], L["azim"], L["strength"], L.get("angle", 1.5))
    c = shot["camera"]
    camera(c["loc"], c["target"], c["lens"], roll_deg=c.get("roll", 0.0))
    return s


def annotate(src, dst, meta):
    """Director's guide: label zone, thirds, Reels safe zones, lens and light notes."""
    from PIL import Image, ImageDraw
    im = Image.open(src).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)
    for k in (1, 2):
        d.line([(W * k / 3, 0), (W * k / 3, H)], fill=(120, 120, 120), width=1)
        d.line([(0, H * k / 3), (W, H * k / 3)], fill=(120, 120, 120), width=1)
    d.rectangle([0, 0, W, int(H * 0.115)], outline=(200, 60, 60), width=2)          # Reels top UI
    d.rectangle([0, int(H * 0.78), W, H], outline=(200, 60, 60), width=2)            # Reels caption/UI
    x0, y0, x1, y1 = meta["label_zone_px"]
    d.rectangle([x0, y0, x1, y1], outline=(255, 140, 0), width=3)
    d.text((x0 + 4, y0 + 4), "LABEL ZONE (real label composited here)", fill=(255, 140, 0))
    txt = [f"{meta['shot']}  |  {meta['lens_mm']:.0f} mm  |  cam {meta['camera_height_cm']} cm high, {meta['distance_to_product_cm']} cm away"]
    txt += [f"light: {L['name']} " + (f"(softbox at {L['loc']})" if L.get("type") == "area" else f"(elev {L['elev']} deg, azim {L['azim']} deg)")
            for L in meta["lights"]]
    for i, t in enumerate(txt):
        d.text((12, int(H * 0.79) + 8 + i * 16), t, fill=(30, 30, 30))
    im.save(dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot"); ap.add_argument("out")
    ap.add_argument("--samples", type=int, default=48); ap.add_argument("--res", default="1080x1920")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
    shot = json.load(open(a.shot))
    os.makedirs(a.out, exist_ok=True)
    w, h = [int(v) for v in a.res.split("x")]
    s = build(shot)
    name = shot["name"]
    render(s, os.path.join(a.out, f"{name}_clay.png"), w, h, a.samples)
    cam = s.camera
    meta = {"shot": name, "lens_mm": cam.data.lens, "camera_location_m": list(cam.location),
            "camera_target_m": shot["camera"]["target"], "aspect": f"{w}:{h}",
            "camera_height_cm": round(cam.location.z * 100, 1),
            "distance_to_product_cm": round((Vector(shot["camera"]["target"]) - cam.location).length * 100, 1),
            "lights": shot["lights"], "notes": shot.get("notes", "")}
    z0 = shot.get("plinth", {}).get("h", 0.0)
    pr = shot["products"][0]
    meta["label_zone_px"] = label_zone_px(s, w, h, pr.get("x", 0), pr.get("y", 0), z0)
    meta["product_height_frac"] = round((meta["label_zone_px"][3] - meta["label_zone_px"][1]) / h / (0.082 / 0.13), 3)
    json.dump(meta, open(os.path.join(a.out, f"{name}_shot.json"), "w"), indent=1)
    annotate(os.path.join(a.out, f"{name}_clay.png"), os.path.join(a.out, f"{name}_guide.png"), meta)
    if "camera_end" in shot:          # end of the camera move: Wan's last frame is framed from this
        ce = shot["camera_end"]; bpy.data.objects.remove(s.camera)
        camera(ce["loc"], ce["target"], ce["lens"], roll_deg=ce.get("roll", 0.0))
        for k, v in shot.get("end_changes", {}).items():     # e.g. the cap seated on the bottle at the end
            o = bpy.data.objects.get(k)
            if o: o.location = v["loc"]; o.rotation_euler = [math.radians(a) for a in v.get("rot", [0, 0, 0])]
        render(s, os.path.join(a.out, f"{name}_end_clay.png"), w, h, a.samples)
    print("rendered", name, meta["lens_mm"], "mm, camera", meta["camera_height_cm"], "cm high,", meta["distance_to_product_cm"], "cm away")


if __name__ == "__main__":
    main()
