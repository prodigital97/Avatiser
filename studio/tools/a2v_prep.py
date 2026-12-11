#!/usr/bin/env python3
"""Asset prep for reference-to-video (HappyWan reference mode): turn client photos into clean, single-subject cards.

  python3 -I studio/tools/a2v_prep.py pack  IN OUT [--crop x0,y0,x1,y1] [--keep x0,y0,x1,y1,width ...] [--grey 119]
  python3 -I studio/tools/a2v_prep.py plate IN OUT --ratio 9:16 [--crop x0,y0,x1,y1]
  python3 -I studio/tools/a2v_prep.py face  IN OUT [--crop x0,y0,x1,y1]

pack:  keys a plain studio background (sampled from the border) to flat neutral grey, keeps only what is connected to the
       product (white print on the pack survives because only background regions touching the border are removed),
       then centres the product on a 3:4 grey card, long side 2048 px, product about 80% of the card height.
       --keep draws one or more thick line segments (x0,y0 -> x1,y1, given width) around the product; anything outside
       them is removed, which drops graphics such as a brush stroke printed behind the pack.
plate: cover-crops a location / set image to the output ratio (no people, no product: that is the prompt's job).
face:  crops and pads a casting photo onto a 3:4 card, long side 2048, without retouching.
One subject per card: the model cannot tell subjects apart inside a collage, so split sheets into separate cards.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["pack", "plate", "face"])
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--crop"); ap.add_argument("--keep", nargs="*", default=[])
ap.add_argument("--grey", type=int, default=119)  # 18% grey in sRGB
ap.add_argument("--ratio", default="9:16"); ap.add_argument("--tol", type=float, default=14.0)
a = ap.parse_args()

im = Image.open(a.inp).convert("RGB")
if a.crop:
    im = im.crop(tuple(int(v) for v in a.crop.split(",")))


def card(fg, alpha, grey, long_side=2048, fill=0.8):
    """Centre the alpha's bounding box on a 3:4 grey card."""
    ys, xs = np.nonzero(np.asarray(alpha) > 8)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    fg, alpha = fg.crop(box), alpha.crop(box)
    W, H = round(long_side * 3 / 4), long_side
    s = min(H * fill / fg.height, W * 0.86 / fg.width)
    size = (max(1, round(fg.width * s)), max(1, round(fg.height * s)))
    fg, alpha = fg.resize(size, Image.LANCZOS), alpha.resize(size, Image.LANCZOS)
    c = Image.new("RGB", (W, H), (grey,) * 3)
    c.paste(fg, ((W - size[0]) // 2, (H - size[1]) // 2), alpha)
    return c


if a.mode == "pack":
    arr = np.asarray(im)
    lab = cv2.cvtColor(arr, cv2.COLOR_RGB2LAB).astype(np.float32)
    border = np.concatenate([lab[:8].reshape(-1, 3), lab[-8:].reshape(-1, 3), lab[:, :8].reshape(-1, 3),
                             lab[:, -8:].reshape(-1, 3)])
    d = np.linalg.norm(lab - np.median(border, axis=0), axis=2)
    near = (d < a.tol).astype(np.uint8)
    n, lbl = cv2.connectedComponents(near, connectivity=4)
    edge = set(np.unique(np.concatenate([lbl[0], lbl[-1], lbl[:, 0], lbl[:, -1]]))) - {0}
    bg = np.isin(lbl, list(edge)) & (near > 0)
    fg = (~bg).astype(np.uint8) * 255
    if a.keep:
        m = Image.new("L", im.size, 0); dr = ImageDraw.Draw(m)
        for k in a.keep:
            x0, y0, x1, y1, w = (int(v) for v in k.split(","))
            dr.line((x0, y0, x1, y1), fill=255, width=w)
        fg = np.minimum(fg, np.asarray(m))
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    alpha = Image.fromarray(fg).filter(ImageFilter.GaussianBlur(1.2))
    card(im, alpha, a.grey).save(a.out, quality=95)
elif a.mode == "face":
    card(im, Image.new("L", im.size, 255), a.grey, fill=1.0).save(a.out, quality=95)
else:
    rw, rh = (int(v) for v in a.ratio.split(":"))
    W = im.width if im.width / im.height < rw / rh else round(im.height * rw / rh)
    H = round(W * rh / rw)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    s = 1920 / max(W, H)
    im.resize((round(W * s), round(H * s)), Image.LANCZOS).save(a.out, quality=95)
print("ok", a.out)
