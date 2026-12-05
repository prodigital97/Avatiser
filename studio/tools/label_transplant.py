#!/usr/bin/env python3
"""Transplant a correct pack label onto a bottle whose label the image model scrambled.

Image models letter a label well when the bottle stands upright or on a gentle diagonal, and scramble it
when the bottle lies on its side. Edit models asked to "re-letter only the label" tend to replace the whole
bottle instead. For a bottle seen roughly front-on, this is deterministic and free:

  1. crop the label (border included) from a still where it is right, rotate it to the target's
     orientation, scale it uniformly to fit the target label area, centre it on plain label stock;
  2. take out the source's own lighting (divide by its large median blur) and put in the target's
     (multiply by the target label area's large median blur, which drops the scrambled text but keeps the
     cylinder shading, the colour cast and any highlight);
  3. paste with a feathered edge.

usage: label_transplant.py SRC.png X0,Y0,X1,Y1 DST.png X0,Y0,X1,Y1 OUT.png [--rotate 90] [--pad 8] [--k 101]
                           [--blank X0,Y0,X1,Y1 ...] [--border]
  SRC box: the label's lettering in the source (border included or not); DST box: the label's printed border
  in the target; --blank: source areas to paint over with plain stock first (props overlapping the label);
  --border: draw the printed border line on the target box (when the source crop leaves it out); --rotate is counter-clockwise degrees (90: the
  source's top goes to the left, i.e. an upright bottle becomes one lying with its pump on the left);
  --pad grows the target box so the old border lines are covered.
"""
import argparse
import cv2
import numpy as np
from PIL import Image, ImageFilter


def box(s):
    return tuple(int(v) for v in s.split(","))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("src_box", type=box)
    ap.add_argument("dst"); ap.add_argument("dst_box", type=box); ap.add_argument("out")
    ap.add_argument("--rotate", type=int, default=0); ap.add_argument("--pad", type=int, default=8)
    ap.add_argument("--k", type=int, default=101)
    ap.add_argument("--blank", type=box, nargs="*", default=[]); ap.add_argument("--border", action="store_true")
    a = ap.parse_args()

    full = Image.open(a.src).convert("RGB")
    sa = np.asarray(full.crop(a.src_box)).reshape(-1, 3)
    stock0 = tuple(int(v) for v in np.median(sa[sa.sum(1) > np.percentile(sa.sum(1), 40)], 0))
    sx0, sy0, sx1, sy1 = a.src_box
    no_print = Image.new("L", (sx1 - sx0, sy1 - sy0), 0)   # blanked areas carry no print, with a margin
    for bx in a.blank:
        full.paste(stock0, bx)
        no_print.paste(255, (bx[0] - sx0 - 6, bx[1] - sy0 - 6, bx[2] - sx0 + 6, bx[3] - sy0 + 6))
    src = full.crop(a.src_box).rotate(a.rotate, expand=True, resample=Image.BICUBIC)
    no_print = no_print.rotate(a.rotate, expand=True)
    dst = Image.open(a.dst).convert("RGB")
    x0, y0, x1, y1 = a.dst_box
    x0, y0, x1, y1 = x0 - a.pad, y0 - a.pad, x1 + a.pad, y1 + a.pad
    W, H = x1 - x0, y1 - y0
    k = a.k | 1

    m_in = round(0.05 * min(W, H)) if a.border else 0          # breathing room inside a drawn border
    s = min((W - 2 * (a.pad + m_in)) / src.width, (H - 2 * (a.pad + m_in)) / src.height)
    lab = src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)
    # print as a darkening ratio, from luminance only (dividing colour channels amplifies noise in the label's
    # near-zero blue: pink streaks). The block's own lighting is flattened on the block alone, with reflected
    # edges, so nothing of the source's shading or crop edge reaches the canvas.
    lum = cv2.cvtColor(np.asarray(lab), cv2.COLOR_RGB2GRAY)
    r = min(k, 255) // 2
    padded = cv2.copyMakeBorder(lum, r, r, r, r, cv2.BORDER_REFLECT)
    light = cv2.medianBlur(padded, min(k, 255))[r:-r, r:-r].astype(np.float32) + 1
    ratio = np.clip(lum.astype(np.float32) / light, 0, 1)
    t = np.clip((ratio - 0.78) / 0.15, 0, 1); t = t * t * (3 - 2 * t)   # keep ink, drop residual lighting
    ratio = ratio * (1 - t) + t
    npm = np.asarray(no_print.resize(lab.size).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., ] / 255
    ratio = ratio * (1 - npm) + npm
    detail = np.ones((H, W), np.float32)
    ox, oy = (W - lab.width) // 2, (H - lab.height) // 2
    detail[oy:oy + lab.height, ox:ox + lab.width] = ratio
    if a.border:
        lw = max(2, round(0.009 * min(W, H)))
        cv2.rectangle(detail, (a.pad, a.pad), (W - 1 - a.pad, H - 1 - a.pad), float(np.percentile(ratio, 1)), lw,
                      cv2.LINE_AA)
    detail = detail[..., None]
    region = np.asarray(dst.crop((x0, y0, x1, y1)))
    dst_light = cv2.medianBlur(region, min(k, 255)).astype(np.float32)
    dst_light = cv2.GaussianBlur(dst_light, (0, 0), 6)
    out = np.clip(detail * dst_light, 0, 255).astype(np.uint8)
    # matched synthetic grain (the target's own high-pass would carry ghosts of the scrambled text back in)
    hp = region.astype(np.float32) - cv2.GaussianBlur(region, (0, 0), 1.2).astype(np.float32)
    sd = float(np.median(np.abs(hp))) * 1.4826
    noise = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6)[..., None]
    out = np.clip(out.astype(np.float32) + noise * sd / max(noise.std(), 1e-6), 0, 255).astype(np.uint8)

    m = Image.new("L", (W, H), 0)
    m.paste(255, (3, 3, W - 3, H - 3))
    dst.paste(Image.fromarray(out), (x0, y0), m.filter(ImageFilter.GaussianBlur(2.5)))
    dst.save(a.out)
    print(f"{a.out}: label {lab.width}x{lab.height} into {W}x{H} at ({x0},{y0}); scale {s:.2f}")


if __name__ == "__main__":
    main()
