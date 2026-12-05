#!/usr/bin/env python3
"""Spec-campaign reel: a laptop "screen recording" hook, then one still per beat with hard cuts.

The format comes from reel DfmuKxXseeb (see studio/projects/skinbell-summer-scoop/ref-analysis.md):
- a 4.2 s hook: a laptop shows the campaign gallery, which scrolls in short flicks on the beat, with a serif caption
  above it;
- then nine static stills, about 1.03 s each, with hard cuts and no motion. One of them is a triptych of three
  horizontal bands.

    python3 studio/tools/spec_reel.py REEL.json STILLS_DIR OUT_DIR [--audio WAV]

REEL.json:
  name           output file stem (OUT_DIR/<name>.mp4)
  shots          nine entries in cut order:
                   {"id", "file", "x": 0.5, "y": 0.5}       the anchors pick the crop position in each format
                   {"id", "triptych": [{"file", "box": [x0, y0, x1, y1]}, x3]}   bands cut from source boxes
  hook           {"laptop": file, "screen": "white" | "green", "clean": [[x0, y0, x1, y1], ...] (boxes in the
                  laptop file, patched from the bezel to their left), "caption": [lines], "title": gallery title,
                  "caption_y": 0.235, "shadow": [r, g, b], "screen_tint": [r, g, b, mix]}
  cuts, scroll_at  optional overrides of the reference's timings
A still "<file stem>_fixed.png" (from a label fix) is used in place of the file when it exists.

Writes OUT_DIR/feed (3:4), story (9:16), grid.jpg, <id>.jpg for the triptych, hook.mp4, and <name>.mp4.
"""
import argparse, json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "assets", "fonts", "InstrumentSerif-Regular.ttf")
W, H, FPS = 1080, 1920, 30
CUTS = [4.20, 5.25, 6.33, 7.33, 8.37, 9.38, 10.47, 11.48, 12.55, 13.55]   # end of hook, then end of each still
SCROLL_AT = [0.30, 0.82, 1.30, 1.72, 2.20, 2.68, 3.15, 3.62]              # gallery flicks in the hook


def load(d, f):
    stem, _ = os.path.splitext(f)
    p = os.path.join(d, stem + "_fixed.png")
    return Image.open(p if os.path.exists(p) else os.path.join(d, f)).convert("RGB")


def cover(im, w, h, x=0.5, y=0.5):
    """scale to cover w x h and crop; x and y anchor the crop (0 left/top, 1 right/bottom)"""
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    ox, oy = round((im.width - w) * x), round((im.height - h) * y)
    return im.crop((ox, oy, ox + w, oy + h))


def triptych(d, bands):
    out = Image.new("RGB", (W, H))
    bh = H // 3
    for i, b in enumerate(bands):
        h = bh if i < 2 else H - 2 * bh
        out.paste(cover(load(d, b["file"]).crop(tuple(b["box"])), W, h), (0, i * bh))
    return out


def clean(im, boxes):
    for x0, y0, x1, y1 in boxes:
        w = x1 - x0
        src = im.crop((x0 - w - 8, y0, x0 - 8, y1))
        m = Image.new("L", (w, y1 - y0), 0)
        ImageDraw.Draw(m).rectangle((3, 3, w - 4, y1 - y0 - 4), fill=255)
        im.paste(src, (x0, y0), m.filter(ImageFilter.GaussianBlur(2)))
    return im


def gallery(frames, title, cols=3, cell=(300, 400), gap=6, bar=64):
    """a photo-app gallery page: top bar, then the campaign in rows of 3 (3:4 thumbnails), repeated to scroll"""
    rows = (len(frames) + cols - 1) // cols
    cw, ch = cell
    gw = cols * cw + (cols - 1) * gap
    page = Image.new("RGB", (gw, bar + 2 * rows * (ch + gap)), (18, 18, 20))
    dr = ImageDraw.Draw(page)
    dr.text((14, 16), title, font=ImageFont.truetype(FONT, 30), fill=(235, 235, 235))
    dr.text((gw - 130, 20), f"{len(frames)} photos", font=ImageFont.truetype(FONT, 22), fill=(150, 150, 150))
    for k in range(2 * len(frames)):
        r, c = divmod(k, cols)
        page.paste(cover(frames[k % len(frames)], cw, ch), (c * (cw + gap), bar + r * (ch + gap)))
    return page, ch + gap


def screen_quad(laptop, mode):
    """the generated laptop's blank screen: (corners TL, TR, BR, BL; paste mask).
    "white": the largest connected near-white region (the dark bezel isolates it from the deck), generated front-on,
    so a robust box (edges where rows / columns are mostly screen) and a polygon mask.
    "green": chroma-key green, for scenes full of white walls and for screens seen at an angle. The corners come from
    the region's convex hull reduced to 4 points (true perspective), and the mask is the key itself, so a camera
    notch or anything else over the screen stays on top of the pasted content."""
    import cv2
    a = np.asarray(laptop).astype(int)
    if mode == "green":
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        m = ((g > 110) & (g > r + 50) & (g > b + 40)).astype(np.uint8)
    else:
        lum = np.asarray(laptop.convert("L"))
        m = (lum > np.percentile(lum, 99.5) * 0.78).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    reg = (lab == big).astype(np.uint8)
    if mode == "green":
        cs, _ = cv2.findContours(reg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        hull = cv2.convexHull(max(cs, key=cv2.contourArea))
        peri = cv2.arcLength(hull, True)
        for eps in np.linspace(0.005, 0.1, 40):
            poly = cv2.approxPolyDP(hull, eps * peri, True)
            if len(poly) <= 4:
                break
        pts = poly[:, 0, :].astype(float)
        c = pts.mean(0)
        pts = pts + (pts - c) / np.linalg.norm(pts - c, axis=1, keepdims=True) * 2     # 2 px past the keyed edge
        s_, d_ = pts.sum(1), pts[:, 0] - pts[:, 1]
        quad = [tuple(pts[s_.argmin()]), tuple(pts[d_.argmax()]), tuple(pts[s_.argmax()]), tuple(pts[d_.argmin()])]
        # key: green pixels plus their 1-2 px fringe (the screen colour spill), softened
        g_amt = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - 15) / 40.0, 0, 1)
        key = cv2.dilate((g_amt * 255).astype(np.uint8), np.ones((5, 5), np.uint8))
        hullmask = np.zeros_like(reg); cv2.fillConvexPoly(hullmask, hull, 1)
        mask = Image.fromarray(key * hullmask).filter(ImageFilter.GaussianBlur(0.8))
        return quad, mask
    rows, cols = reg.sum(1), reg.sum(0)
    ys, xs = np.where(rows > rows.max() * 0.5)[0], np.where(cols > cols.max() * 0.5)[0]
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    quad = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    mask = Image.new("L", laptop.size, 0)
    ImageDraw.Draw(mask).polygon(quad, fill=255)
    return quad, mask.filter(ImageFilter.GaussianBlur(0.8))


def persp_coeffs(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def caption_layer(lines, y_frac, shadow_rgb):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    f = ImageFont.truetype(FONT, 66)
    y = int(H * y_frac)
    for line in lines:
        dr.text(((W - dr.textlength(line, font=f)) / 2, y), line, font=f, fill=(255, 255, 255, 255))
        y += 70
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 0.45)
    shadow = Image.new("RGBA", (W, H), (*shadow_rgb, 0)); shadow.putalpha(sh)
    return Image.alpha_composite(shadow, lay).rotate(-2.0, resample=Image.BICUBIC, center=(W / 2, H * (y_frac + 0.035)))


def hook_frames(cfg, bg, frames, cuts, scroll_at):
    quad, mask = screen_quad(bg, cfg.get("screen", "white"))
    page, row = gallery(frames, cfg.get("title", ""))
    vw = page.width
    sw = (np.hypot(*np.subtract(quad[1], quad[0])) + np.hypot(*np.subtract(quad[2], quad[3]))) / 2
    sh = (np.hypot(*np.subtract(quad[3], quad[0])) + np.hypot(*np.subtract(quad[2], quad[1]))) / 2
    vh = round(vw * sh / max(sw, 1))
    cap = caption_layer(cfg["caption"], cfg.get("caption_y", 0.235), cfg.get("shadow", [40, 5, 0]))
    coeffs = persp_coeffs(quad, [(0, 0), (vw, 0), (vw, vh), (0, vh)])
    tr, tg, tb, tmix = cfg.get("screen_tint", [30, 10, 6, 0.08])
    for i in range(round(cuts[0] * FPS)):
        t = i / FPS
        k = sum(1 for s in scroll_at if t >= s + 0.15)        # finished flicks
        part = 0.0
        for s in scroll_at:
            if s <= t < s + 0.15:                              # a 0.15 s ease-out flick
                u = (t - s) / 0.15; part = 1 - (1 - u) ** 3
        off = min((k + part) * row * 0.5, page.height - vh)    # half a row per flick
        view = page.crop((0, round(off), vw, round(off) + vh))
        warped = view.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
        warped = Image.blend(warped, Image.new("RGB", (W, H), (tr, tg, tb)), tmix)   # ambient light on the glass
        fr = bg.copy(); fr.paste(warped, (0, 0), mask)
        yield Image.alpha_composite(fr.convert("RGBA"), cap).convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("stills"); ap.add_argument("out"); ap.add_argument("--audio")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    cuts, scroll_at = cfg.get("cuts", CUTS), cfg.get("scroll_at", SCROLL_AT)
    for sub in ("feed", "story"):
        os.makedirs(os.path.join(a.out, sub), exist_ok=True)

    full, anchors = {}, {}
    for s in cfg["shots"]:
        if "triptych" in s:
            full[s["id"]] = triptych(a.stills, s["triptych"])
            full[s["id"]].save(os.path.join(a.out, s["id"] + ".jpg"), quality=94)
        else:
            full[s["id"]] = load(a.stills, s["file"])
        anchors[s["id"]] = (s.get("x", 0.5), s.get("y", 0.5))
    ids = [s["id"] for s in cfg["shots"]]
    story = {i: cover(full[i], W, H, *anchors[i]) for i in ids}
    feed = {i: cover(full[i], 1080, 1440, *anchors[i]) for i in ids}
    for n, i in enumerate(ids, 1):
        story[i].save(os.path.join(a.out, "story", f"{n:02d}-{i}.jpg"), quality=94)
        feed[i].save(os.path.join(a.out, "feed", f"{n:02d}-{i}.jpg"), quality=94)
    g = Image.new("RGB", (3 * 1080 + 2 * 12, 3 * 1440 + 2 * 12), (255, 255, 255))
    for n, i in enumerate(ids):
        r, c = divmod(n, 3); g.paste(feed[i], (c * 1092, r * 1452))
    g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(os.path.join(a.out, "grid.jpg"), quality=92)

    def enc(path):
        return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                 "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    hk = cfg["hook"]
    bg = cover(clean(Image.open(os.path.join(a.stills, hk["laptop"])).convert("RGB"), hk.get("clean", [])), W, H)
    p = enc(os.path.join(a.out, "hook.mp4"))
    for fr in hook_frames(hk, bg, [feed[i] for i in ids], cuts, scroll_at):
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

    tmp = os.path.join(a.out, "_stills.mp4")
    p = enc(tmp)
    for i, (t0, t1) in zip(ids, zip(cuts, cuts[1:])):
        b = story[i].tobytes()
        for _ in range(round(t1 * FPS) - round(t0 * FPS)):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(a.out, "hook.mp4"), "-i", tmp]
    cmd += ["-i", a.audio] if a.audio else []
    cmd += ["-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]"]
    cmd += ["-map", "2:a", "-c:a", "aac", "-b:a", "192k", "-shortest"] if a.audio else []
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            os.path.join(a.out, cfg["name"] + ".mp4")]
    subprocess.run(cmd, check=True)
    os.remove(tmp)
    print("done:", os.path.join(a.out, cfg["name"] + ".mp4"))


if __name__ == "__main__":
    main()
