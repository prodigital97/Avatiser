#!/usr/bin/env python3
"""Export the NOAK social package: every still in feed 4:5 (1080x1350), square 1:1 (1080x1080) and story 9:16
(1080x1920), cropped around a per-image focal point, plus a 3x3 profile-grid preview and a zip.

  python3 -I export.py PLAN.json OUT_DIR

PLAN.json: {"posts": [{"name": "01-hero-pen", "src": "/abs/path.png", "fx": 0.5, "fy": 0.4}, ...],
            "grid": ["01-hero-pen", ...9 names]}
fx/fy: the focal point as a fraction of width/height (default 0.5/0.5); crops centre on it, clamped to the frame.
"""
import json, os, sys, zipfile
from PIL import Image, ImageFilter

plan, out = json.load(open(sys.argv[1])), sys.argv[2]
SIZES = {"feed-4x5": (1080, 1350), "square-1x1": (1080, 1080), "story-9x16": (1080, 1920)}


def crop(im, w, h, fx, fy):
    W, H = im.size
    s = max(w / W, h / H)
    im = im.resize((round(W * s), round(H * s)), Image.LANCZOS)
    W, H = im.size
    x = min(max(round(fx * W - w / 2), 0), W - w)
    y = min(max(round(fy * H - h / 2), 0), H - h)
    return im.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(1.2, 40, 2))


for d in SIZES:
    os.makedirs(os.path.join(out, d), exist_ok=True)
made = {}
for p in plan["posts"]:
    im = Image.open(p["src"]).convert("RGB")
    for d, (w, h) in SIZES.items():
        f = os.path.join(out, d, f"{p['name']}.jpg")
        crop(im, w, h, p.get("fx", .5), p.get("fy", .5)).save(f, quality=93, optimize=True)
        made.setdefault(d, {})[p["name"]] = f

# 3x3 profile grid preview (Instagram shows feed posts as 4:5 tiles in the profile grid).
g = plan.get("grid", [])[:9]
if g:
    tw, th, gap = 360, 450, 4
    sheet = Image.new("RGB", (3 * tw + 2 * gap, 3 * th + 2 * gap), (255, 255, 255))
    for i, n in enumerate(g):
        t = Image.open(made["feed-4x5"][n]).resize((tw, th), Image.LANCZOS)
        sheet.paste(t, ((i % 3) * (tw + gap), (i // 3) * (th + gap)))
    sheet.save(os.path.join(out, "grid-preview.jpg"), quality=90)

z = zipfile.ZipFile(os.path.join(out, "NOAK-Social-Package.zip"), "w", zipfile.ZIP_STORED)
for d, files in made.items():
    for n, f in files.items():
        z.write(f, f"{d}/{n}.jpg")
for extra in ("grid-preview.jpg", "CAPTIONS.md"):
    if os.path.exists(os.path.join(out, extra)):
        z.write(os.path.join(out, extra), extra)
z.close()
print(len(plan["posts"]), "posts x", len(SIZES), "formats ->", out)
