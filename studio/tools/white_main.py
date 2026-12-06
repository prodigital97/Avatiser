#!/usr/bin/env python3
"""Place a background-removed product cutout on pure white for a marketplace main image.

    python3 studio/tools/white_main.py CUTOUT.png OUT.jpg [--size 2000] [--fill 0.85] [--by height|width|auto]

Amazon / Nykaa / Flipkart main-image rules: pure white #FFFFFF, product fills about 85% of the frame, no text or
props. The product is trimmed to its alpha box, scaled so its longer side (or the side given by --by) fills FILL of
the canvas, centred, and given a soft synthetic contact shadow so it doesn't float. Cutouts come from Kie's
recraft/remove-background (1 credit).
"""
import argparse
from PIL import Image, ImageFilter, ImageChops

ap = argparse.ArgumentParser()
ap.add_argument("cutout"); ap.add_argument("out")
ap.add_argument("--size", type=int, default=2000); ap.add_argument("--fill", type=float, default=0.85)
ap.add_argument("--by", default="auto", choices=["auto", "height", "width"])
ap.add_argument("--shadow", type=float, default=0.22, help="contact shadow strength 0..1")
ap.add_argument("--matte", type=float, default=28, help="background difference threshold for RGB inputs")
ap.add_argument("--save-cutout", help="also save the trimmed transparent cutout here (for layouts)")
ap.add_argument("--hull", action="store_true",
                help="make the cutout's convex hull opaque: for clear packs (gel windows) and boxes whose white face "
                     "the background remover dropped")
a = ap.parse_args()

src = Image.open(a.cutout)
if src.mode != "RGBA":
    # plain-background studio photo: matte it here (free). Background = median of the border; foreground = pixels
    # that differ from it or are saturated (gold); use with --hull so clear windows and white box faces stay opaque.
    import cv2, numpy as np
    rgb = np.array(src.convert("RGB")).astype(np.int16)
    border = np.concatenate([rgb[:20].reshape(-1, 3), rgb[-20:].reshape(-1, 3), rgb[:, :20].reshape(-1, 3),
                             rgb[:, -20:].reshape(-1, 3)])
    bg = np.median(border, 0)
    diff = cv2.GaussianBlur(np.abs(rgb - bg).max(2).astype(np.float32), (0, 0), 2)
    hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV)
    fg = ((diff > a.matte) | (hsv[..., 1] > 70)).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    src = src.convert("RGBA"); src.putalpha(Image.fromarray(fg))
else:
    src = src.convert("RGBA")
if a.hull:
    import cv2, numpy as np
    m = (np.array(src.split()[3]) > 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.002 * m.size])
    pts = cv2.findNonZero(keep.astype(np.uint8))
    hull = np.zeros_like(m); cv2.fillConvexPoly(hull, cv2.convexHull(pts), 255)
    hull = cv2.erode(hull, np.ones((3, 3), np.uint8))
    src.putalpha(Image.fromarray(np.maximum(hull, np.array(src.split()[3]))))
alpha = src.split()[3].point(lambda v: 255 if v > 8 else 0)
src = src.crop(alpha.getbbox())
if a.save_cutout:
    src.save(a.save_cutout)
w, h = src.size
by = a.by if a.by != "auto" else ("height" if h >= w else "width")
s = a.fill * a.size / (h if by == "height" else w)
src = src.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
w, h = src.size
S = a.size
x, y = (S - w) // 2, (S - h) // 2
canvas = Image.new("RGB", (S, S), (255, 255, 255))

# contact shadow: a flattened, blurred ellipse just under the base
sh = Image.new("L", (S, S), 0)
from PIL import ImageDraw
d = ImageDraw.Draw(sh)
ew, eh = w * 0.92, max(10, w * 0.07)
d.ellipse([S / 2 - ew / 2, y + h - eh / 2, S / 2 + ew / 2, y + h + eh / 2], fill=int(255 * a.shadow))
sh = sh.filter(ImageFilter.GaussianBlur(max(4, w * 0.035)))
canvas = ImageChops.subtract(canvas, Image.merge("RGB", [sh, sh, sh]))
canvas.paste(src, (x, y), src)
canvas.save(a.out, quality=95)
print(a.out, canvas.size, f"product {w}x{h} ({by} fill {a.fill})")
