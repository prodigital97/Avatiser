#!/usr/bin/env python3
"""Stack a match-move breakdown reel: Blender clay viewport (top) / the client's finished film (middle) / graph
editor (bottom). The clay pass comes from match_shots.py --render and is keyed shot for shot to the film, so the
two panels move together; the graph editor shows the real F-curves with a playhead. Audio is the film's own track.

usage: python3 -I compose_match.py MATCH_DIR FILM.mp4 OUT.mp4 [SHOTS.json]
  MATCH_DIR holds clay/####.png and curves.json (from match_shots.py --render / --curves)
"""
import json, os, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose_breakdown import W, PH, GH, TOP, FPS, INTER_B, INTER_M, Graph  # noqa: E402


def safe_curves(src, dst):
    """Graph normalises each curve to its own range; drop flat ones (they'd divide by zero)."""
    c = json.load(open(src))
    c["curves"] = [cv for cv in c["curves"] if max(cv["values"]) - min(cv["values"]) > 1e-6]
    json.dump(c, open(dst, "w"))
    return c


def tag(img, text, sub=None):
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(INTER_B, 19)
    fs = ImageFont.truetype(INTER_M, 16)
    w = d.textlength(text, font=f) + 24
    if sub:
        w = max(w, d.textlength(sub, font=fs) + 24)
    d.rounded_rectangle([14, 14, 14 + w, 50 if not sub else 74], 8, fill=(0, 0, 0, 150))
    d.text((26, 32), text, font=f, fill=(255, 255, 255, 235), anchor="lm")
    if sub:
        d.text((26, 58), sub, font=fs, fill=(180, 205, 230, 235), anchor="lm")


def main(md, film, out, shots_json=None):
    tmp = os.path.join(md, "curves_graph.json")
    meta = safe_curves(os.path.join(md, "curves.json"), tmp)
    n = meta["frame_end"]
    graph = Graph(tmp, n)
    shots = {}
    spec = json.load(open(shots_json))["shots"] if shots_json else []
    for s in spec:
        for f in range(s["f0"], s["f1"] + 1):
            shots[f + 1] = (s["name"].replace("_", " "), s["lens"])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", film, "-vf", f"scale={W}:{PH}:flags=lanczos",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                            "-r", str(FPS), "-i", "-", "-i", film, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                            "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    fsz = W * PH * 3
    for fr in range(1, n + 1):
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        clay = Image.open(os.path.join(md, "clay", f"{fr:04d}.png")).convert("RGB").resize((W, PH), Image.LANCZOS)
        name, lens = shots.get(fr, ("", 50))
        tag(clay, "VIEWPORT  ·  CLAY", f"{name}  ·  {lens} mm" if name else None)
        rend = Image.frombuffer("RGB", (W, PH), buf).copy()
        tag(rend, "RENDER")
        canvas = np.zeros((1920, W, 3), np.uint8)
        canvas[TOP:TOP + PH] = np.asarray(clay)
        canvas[TOP + PH:TOP + 2 * PH] = np.asarray(rend)
        canvas[TOP + 2 * PH:TOP + 2 * PH + GH] = np.clip(graph.frame(fr), 0, 255).astype(np.uint8)
        enc.stdin.write(canvas.tobytes())
    enc.stdin.close()
    enc.wait()
    dec.kill()
    print(out, fr, "frames")


if __name__ == "__main__":
    main(*sys.argv[1:5])
