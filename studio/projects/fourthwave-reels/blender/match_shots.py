#!/usr/bin/env python3
"""Reverse-engineer a client film shot by shot in Blender: one camera, the rebuilt product and proxies keyed per
shot so the Blender camera view lines up with every frame of the film.

The camera sits at the origin looking down +Y (X right, Z up); each shot keys the objects' poses in that camera
space, so a hard cut is a CONSTANT key. shots JSON:
  {"film": "v4.mp4", "fps": 24, "frames": 241,
   "shots": [{"name": "hero", "f0": 210, "f1": 240, "lens": 85, "show": ["dryer", "concentrator", "smoke_L"],
              "keys": {"210": {"dryer": [x, y, z, rx, ry, rz]}, "240": {...}}}]}
Rotations are degrees (XYZ Euler). Objects not keyed in a shot keep their last pose but are hidden unless in `show`.

usage (headless bpy; Workbench needs VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json):
  python3 match_shots.py SHOTS.json FILM.mp4 OUT --check 30,137,225   overlays of Blender view on the film
  python3 match_shots.py SHOTS.json FILM.mp4 OUT --fit SHOT:FRAME:OBJ  refine one key by edge fitting, print it
  python3 match_shots.py SHOTS.json FILM.mp4 OUT --render [--frames a-b] clay viewport pass, 1080x608
  python3 match_shots.py SHOTS.json FILM.mp4 OUT --curves              graph-editor data
"""
import argparse, json, math, os, subprocess, sys

import bpy  # noqa: I001
from bpy_extras import anim_utils

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dryer_rig as rig  # noqa: E402

FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def scene(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = spec.get("fps", 24)
    s.frame_start, s.frame_end = 1, spec["frames"]
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.sensor_width = 36
    cam.data.clip_start = 0.005
    s.collection.objects.link(cam)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    s.camera = cam
    objs = {}
    if spec.get("rig") == "straightener":
        build_straightener(objs)
    else:
        build_dryer(objs)
    for o in objs.values():
        o.rotation_mode = "ZYX"      # heading (Z) first, then screen roll (Y), then tilt toward camera (X)
    w = bpy.data.worlds.new("w")
    s.world = w
    w.color = (0.040, 0.040, 0.042)
    return s, cam, objs


def build_straightener(objs):
    import straightener_rig as sr
    ANCHORS.clear()
    ANCHORS.update(sr.ANCHORS)
    R = sr.build(FONT_B, FONT_M)
    objs["iron"] = R["root"]
    objs["upper"] = R["upper"]
    objs["heat_disc"] = sr.heat_disc("heat_disc")
    objs["ripples"] = sr.ripples("ripples")
    objs["hair"] = rig.hair("hair", 80, 0.5, 0.07, bend=-0.05)
    objs["hair_curl"] = sr.hair_curl("hair_curl")
    objs["hair_wrap"] = sr.hair_wrap("hair_wrap")
    objs["laser"] = sr.laser("laser")
    objs["light_pool"] = rig.wire_cone("light_pool", 0.01, 0.5, 3.0)
    objs["smoke_L"] = rig.wire_box("smoke_L", (1.6, 0.6, 0.9))


def build_dryer(objs):
    R = rig.build(FONT_B, FONT_M)
    objs["dryer"] = R["root"]
    objs["concentrator"] = R["concentrator"]
    objs["outlet"] = R["outlet"]
    objs["cup"] = rig.cup_attachment("cup")
    objs["diffuser"] = rig.diffuser("diffuser")
    objs["diffuser2"] = rig.diffuser("diffuser2")
    objs["cup2"] = rig.cup_attachment("cup2")
    objs["hair"] = rig.hair("hair", 60, 0.45, 0.05, bend=-0.08)
    objs["hair_loop"] = hair_loop()
    objs["smoke_L"] = rig.wire_box("smoke_L", (0.5, 0.25, 0.25))
    objs["light_shaft"] = rig.wire_cone("light_shaft", 0.01, 0.16, 2.6)


def hair_loop():
    """Two interlocking loops of hair (the figure-eight shot), as strand bundles."""
    import random
    rnd = random.Random(4)
    m = rig.mat("hair_proxy", clay=(0.70, 0.72, 0.74, 1))
    o = rig.empty("hair_loop")
    cu = bpy.data.curves.new("hair_loop_strands", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.0006, 1
    for k in range(80):
        off = (rnd.random() - 0.5) * 0.02
        sp = cu.splines.new("POLY")
        sp.points.add(63)
        for i, p in enumerate(sp.points):
            t = i / 63 * 2 * math.pi
            x = 0.09 * math.sin(t) + off
            z = 0.07 * math.sin(2 * t) + off * 0.5
            y = 0.04 * math.cos(t)
            p.co = (x, y, z, 1)
    ob = bpy.data.objects.new("hair_loop_strands", cu)
    ob.data.materials.append(m)
    rig.link(ob, o)
    return o


def set_hidden(o, hide, frame):
    for x in [o] + list(o.children_recursive):
        x.hide_render = hide
        x.keyframe_insert("hide_render", frame=frame)


def apply(spec, s, cam, objs):
    """Key every shot: constant lens and visibility at the cut, pose keys within, constant at the shot's end."""
    for sh in spec["shots"]:
        f0 = sh["f0"] + 1                        # film frame n is Blender frame n + 1
        cam.data.lens = sh["lens"]
        cam.data.keyframe_insert("lens", frame=f0)
        cam.data.shift_x = sh.get("shift", [0, 0])[0]
        cam.data.shift_y = sh.get("shift", [0, 0])[1]
        cam.data.keyframe_insert("shift_x", frame=f0)
        cam.data.keyframe_insert("shift_y", frame=f0)
        for name, o in objs.items():
            set_hidden(o, name not in sh["show"], f0)
        keys = sorted(sh["keys"].items(), key=lambda kv: int(kv[0]))
        for i, (fr, poses) in enumerate(keys):
            if "upper" in poses and not isinstance(poses["upper"], dict):
                UPPER_STATE[:] = poses["upper"]
            for name, p in poses.items():
                o = objs[name]
                if isinstance(p, dict):
                    p = place(hinged(p), sh["lens"])
                    sh["keys"][fr][name] = p           # resolved, so --fit starts from it
                o.location = p[:3]
                o.rotation_euler = [math.radians(a) for a in p[3:6]]
                o.keyframe_insert("location", frame=int(fr) + 1)
                o.keyframe_insert("rotation_euler", frame=int(fr) + 1)
                if len(p) > 6:                          # optional uniform scale (heat bloom, ripples)
                    o.scale = (p[6],) * 3
                    o.keyframe_insert("scale", frame=int(fr) + 1)
    # interpolation: constant on visibility/lens, and on the last key of each shot so cuts are hard
    last_keys = set()
    for sh in spec["shots"]:
        ks = sorted(int(k) for k in sh["keys"])
        last_keys.add(ks[-1] + 1)
    for idb in [cam.data] + [o for o in s.objects]:
        ad = idb.animation_data
        if not ad or not ad.action:
            continue
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                if fc.data_path in ("hide_render", "lens", "shift_x", "shift_y") or int(round(kp.co.x)) in last_keys:
                    kp.interpolation = "CONSTANT"
                else:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()


ANCHORS = {   # recognisable points on the dryer, in the root's frame (root = barrel axis above the handle)
    "root": (0, 0, 0), "neck": (-0.186, 0, 0), "nozzle_tip": (-0.267, 0, 0), "outlet": (-0.19, 0, 0),
    "rear": (0.096, 0, 0), "logo": (-0.112, -0.047, 0.002), "dynamite": (0.007, -0.047, -0.001),
    "dynamite_R": (0.007, 0.047, -0.001), "chevrons": (-0.03, -0.018, -0.116), "buttons": (-0.052, 0, -0.10),
    "nozzle_hump": (-0.221, 0, 0.040), "origin": (0, 0, 0)}


UPPER_STATE = [-0.02, 0, 0.002, 0, 0, 0]
UPPER_ANCHORS = ("logo", "stripe_up")


def hinged(k):
    """Anchors on the straightener's top arm move when it opens: swing them about the hinge by the current angle."""
    a = k.get("anchor")
    if not isinstance(a, str) or a not in UPPER_ANCHORS or a not in ANCHORS:
        return k
    from mathutils import Euler, Vector
    h = Vector(UPPER_STATE[:3])
    R = Euler([math.radians(v) for v in UPPER_STATE[3:6]], "ZYX").to_matrix()
    k = dict(k)
    k["anchor"] = list(h + R @ (Vector(ANCHORS[a]) - h))
    return k


def place(k, lens):
    """{"anchor": name or [x,y,z], "uv": [u, v] (0-1 from top-left), "d": depth, "rot": [rx, ry, rz]} ->
    [x, y, z, rx, ry, rz]: the root position that puts that point of the object at that spot in frame."""
    from mathutils import Euler, Vector
    a = k.get("anchor", "origin")
    a = Vector(ANCHORS[a] if isinstance(a, str) else a)
    rot = k.get("rot", [0, 0, 0])
    R = Euler([math.radians(v) for v in rot], "ZYX").to_matrix()
    if k.get("roll"):                               # extra clockwise turn about the view axis, applied last
        R = Euler((0, math.radians(k["roll"]), 0), "XYZ").to_matrix() @ R
        rot = [math.degrees(v) for v in R.to_euler("ZYX")]
    u, v = k["uv"]
    d = k["d"]
    wdt = d * 36.0 / lens
    P = Vector(((u - 0.5) * wdt, d, (0.5 - v) * wdt * 9 / 16))
    L = P - R @ a
    return [L.x, L.y, L.z] + list(rot) + ([k["scale"]] if "scale" in k else [])


def clay_settings(s, w, h, silhouette=False):
    s.render.engine = "BLENDER_WORKBENCH"
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    sh = s.display.shading
    s.render.film_transparent = False
    if silhouette:
        sh.light, sh.color_type = "FLAT", "SINGLE"
        sh.single_color = (1, 1, 1)
        sh.show_cavity = sh.show_specular_highlight = False
        s.world.color = (0, 0, 0)
        s.display.render_aa = "OFF"
        s.view_settings.view_transform = "Standard"
    else:
        sh.light, sh.color_type = "STUDIO", "MATERIAL"
        sh.show_specular_highlight = True
        sh.show_cavity = True
        sh.cavity_type = "BOTH"
        s.world.color = (0.040, 0.040, 0.042)
        s.display.render_aa = "8"
        s.view_settings.view_transform = "Standard"


def render_to(s, path):
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def film_frame(film, n, w, h, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-vf", f"select=eq(n\\,{n}),scale={w}:{h}",
                    "-frames:v", "1", "-fps_mode", "vfr", out], check=True)
    return out


def check(spec, s, film, out, frames):
    import cv2
    import numpy as np
    clay_settings(s, 640, 360)
    tiles = []
    for n in frames:
        s.frame_set(n + 1)
        cp = os.path.join(out, f"clay_{n:04d}.png")
        render_to(s, cp)
        fp = film_frame(film, n, 640, 360, os.path.join(out, f"film_{n:04d}.png"))
        c, f = cv2.imread(cp), cv2.imread(fp)
        edges = cv2.Canny(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), 40, 120)
        ov = f.copy()
        ov[edges > 0] = (255, 255, 0)
        blend = cv2.addWeighted(f, 0.5, c, 0.5, 0)
        row = np.hstack([ov, blend])
        cv2.putText(row, str(n), (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        tiles.append(row)
    sheet = np.vstack(tiles)
    p = os.path.join(out, "check_" + "_".join(map(str, frames))[:60] + ".jpg")
    cv2.imwrite(p, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(p)


def fit(spec, s, cam, objs, film, out, sel):
    """Pattern search on [x, y, z, rx, ry, rz] of one object at one key, scoring the rendered outline against the
    film's edges (chamfer: mean distance from outline pixels to the nearest film edge)."""
    import cv2
    import numpy as np
    shot_name, frame, obj = sel.split(":")
    frame = int(frame)
    sh = next(x for x in spec["shots"] if x["name"] == shot_name)
    W, H = 384, 216
    fp = film_frame(film, frame, W, H, os.path.join(out, f"fitfilm_{frame}.png"))
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.imread(fp), cv2.COLOR_BGR2GRAY), (5, 5), 0)
    fe = cv2.Canny(g, 25, 70)
    dt = cv2.distanceTransform(255 - fe, cv2.DIST_L2, 3)
    clay_settings(s, W, H, silhouette=True)
    o = objs[obj]
    mine = {o} | set(o.children_recursive)          # fit against the object alone, not smoke boxes or proxies
    hide = {n: (x not in mine) for n, x in objs.items()}
    s.frame_set(frame + 1)
    for n, x in objs.items():
        for y in [x] + list(x.children_recursive):
            y.hide_render = hide[n]
    if o.animation_data:
        o.animation_data_clear()
    p = list(sh["keys"][str(frame)][obj])
    tmp = f"/dev/shm/fit_sil_{os.getpid()}.png"

    def score(q):
        o.location = q[:3]
        o.rotation_euler = [math.radians(a) for a in q[3:6]]
        render_to(s, tmp)
        m = cv2.imread(tmp, cv2.IMREAD_GRAYSCALE)
        cnt = cv2.Canny(m, 50, 150)
        ys, xs = np.nonzero(cnt)
        if len(xs) < 30:
            return 99.0
        return float(np.minimum(dt[ys, xs], 12).mean())

    free = [i for i, c in enumerate("xyzXYZ") if c in os.environ.get("FIT_PARAMS", "xyz")]
    steps = [0.01 * p[1], 0.03 * p[1], 0.01 * p[1], 3.0, 3.0, 3.0]
    best = score(p)
    print("start", round(best, 3), p)
    for level in range(6):
        improved = True
        while improved:
            improved = False
            for i in free:
                for sgn in (1, -1):
                    q = list(p)
                    q[i] += sgn * steps[i]
                    sc = score(q)
                    if sc < best - 1e-4:
                        best, p, improved = sc, q, True
        steps = [x / 2 for x in steps]
    print("best", round(best, 3), json.dumps([round(v, 4) for v in p]))


def curves(s, out):
    data = []
    for o in s.objects:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        for fc in cb.fcurves:
            if fc.data_path not in ("location", "rotation_euler"):
                continue
            vals = [fc.evaluate(fr) for fr in range(s.frame_start, s.frame_end + 1)]
            if max(vals) - min(vals) < 1e-6:
                continue
            data.append({"obj": o.name, "path": fc.data_path, "index": fc.array_index, "values": vals,
                         "keys": [kp.co.x for kp in fc.keyframe_points]})
    json.dump({"frame_start": s.frame_start, "frame_end": s.frame_end, "fps": s.render.fps,
               "anim_end": s.frame_end, "curves": data}, open(os.path.join(out, "curves.json"), "w"))
    print("curves", len(data))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("shots"); ap.add_argument("film"); ap.add_argument("out")
    ap.add_argument("--check"); ap.add_argument("--fit"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--curves", action="store_true"); ap.add_argument("--frames")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    spec = json.load(open(a.shots))
    s, cam, objs = scene(spec)
    apply(spec, s, cam, objs)
    if a.check:
        check(spec, s, a.film, a.out, [int(x) for x in a.check.split(",")])
    elif a.fit:
        fit(spec, s, cam, objs, a.film, a.out, a.fit)
    elif a.curves:
        curves(s, a.out)
    elif a.render:
        lo, hi = (int(x) for x in (a.frames or f"1-{spec['frames']}").split("-"))
        clay_settings(s, 1080, 608)
        s.frame_start, s.frame_end = lo, hi
        s.render.image_settings.file_format = "PNG"
        s.render.filepath = os.path.join(a.out, "clay", "####")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
