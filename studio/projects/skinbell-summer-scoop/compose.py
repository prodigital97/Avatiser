"""Summer Scoop compositor: everything after generation is done here, locally and free.

  python3 compose.py STILLS_DIR OUT_DIR [--audio WAV]

Writes to OUT_DIR:
  C6-triptych.jpg        three bands (swirl / hand + bottle / swatch), as the reference's shot 6
  feed/*.jpg             the nine campaign images at 1080x1440 (3:4, the Instagram grid crop)
  story/*.jpg            the same at 1080x1920 (9:16)
  grid.jpg               the 3x3 campaign grid
  hook.mp4               the laptop shot: the campaign gallery scrolls on the screen in beat-length bursts,
                         serif caption above, as in the reference's 4.2 s screen-recording hook
  summer-scoop.mp4       the reel: hook, then one still per cut at the reference's cut times (hard cuts)

Cut times (s) are measured from the reference (frame differences at 60 fps; every shot is static).
"""
import argparse, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "assets", "fonts", "InstrumentSerif-Regular.ttf")
W, H, FPS = 1080, 1920, 30
CUTS = [4.20, 5.25, 6.33, 7.33, 8.37, 9.38, 10.47, 11.48, 12.55, 13.55]   # end of hook, then end of each still
SCROLL_AT = [0.30, 0.82, 1.30, 1.72, 2.20, 2.68, 3.15, 3.62]              # gallery scroll bursts in the hook
ORDER = ["C1-flatlay", "C2-wink", "C3-float", "C4-swoosh", "C5-nozzle", "C6-triptych", "C7-sandwich", "C8-drizzle", "C9-stack"]
CAPTION = ["Making sunscreen look", "good enough to eat (don't)"]


# third-party marks the generator drew in (the laptop maker's logo on the bezel): box -> patched from the bezel to its left
CLEAN = {"H0-laptop": [(758, 1692, 862, 1723)]}


def clean(name, im):
    for x0, y0, x1, y1 in CLEAN.get(name, []):
        w = x1 - x0
        src = im.crop((x0 - w - 8, y0, x0 - 8, y1))
        m = Image.new("L", (w, y1 - y0), 0)
        ImageDraw.Draw(m).rectangle((3, 3, w - 4, y1 - y0 - 4), fill=255)
        im.paste(src, (x0, y0), m.filter(ImageFilter.GaussianBlur(2)))
    return im


def cover(im, w, h, anchor=0.5):
    """scale to cover w x h, crop; anchor picks the vertical crop position (0 top, 1 bottom)"""
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = round((im.height - h) * anchor)
    return im.crop((x, y, x + w, y + h))


def still(d, n):
    """the approved version of a still: the label-fixed one (labels.sh) when there is one"""
    p = f"{d}/{n}_fixed.png"
    return Image.open(p if os.path.exists(p) else f"{d}/{n}.png").convert("RGB")


def triptych(d):
    out = Image.new("RGB", (W, H))
    bands = [("C6a-swirl", 0.5), ("C6b-hold", 0.5), ("C6c-swatch", 0.5)]
    bh = H // 3
    for i, (n, a) in enumerate(bands):
        out.paste(cover(still(d, n), W, bh if i < 2 else H - 2 * bh, a), (0, i * bh))
    return out


def gallery(frames, cols=3, cell=(300, 400), gap=6, bar=64):
    """a photo-app gallery page: top bar, then the campaign in rows of 3 (3:4 thumbnails), repeated to scroll"""
    rows = (len(frames) + cols - 1) // cols
    cw, ch = cell
    gw = cols * cw + (cols - 1) * gap
    page = Image.new("RGB", (gw, bar + 2 * rows * (ch + gap)), (18, 18, 20))
    dr = ImageDraw.Draw(page)
    f = ImageFont.truetype(FONT, 30)
    dr.text((14, 16), "Summer Scoop", font=f, fill=(235, 235, 235))
    dr.text((gw - 130, 20), "9 photos", font=ImageFont.truetype(FONT, 22), fill=(150, 150, 150))
    for k in range(2 * len(frames)):
        im = cover(frames[k % len(frames)], cw, ch)
        r, c = divmod(k, cols)
        page.paste(im, (c * (cw + gap), bar + r * (ch + gap)))
    return page, bar, ch + gap


def screen_quad(laptop):
    """corners of the generated laptop's blank white screen, as TL, TR, BR, BL: the largest connected
    near-white region (the aluminium deck is bright too, but greyer and not connected). The screen was generated
    front-on and parallel to the lens, so a robust box (each edge where the region's rows/columns are mostly
    white) is more reliable than corner extremes, which light fall-off in a corner pulls inward."""
    import cv2
    a = np.asarray(laptop.convert("L"))
    m = (a > np.percentile(a, 99.5) * 0.78).astype(np.uint8)          # the dark bezel isolates the screen
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    r = lab == big
    rows, cols = r.sum(1), r.sum(0)
    ys, xs = np.where(rows > rows.max() * 0.5)[0], np.where(cols > cols.max() * 0.5)[0]
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def persp_coeffs(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def caption_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    f = ImageFont.truetype(FONT, 66)
    y = int(H * 0.235)
    for line in CAPTION:
        tw = dr.textlength(line, font=f)
        dr.text(((W - tw) / 2, y), line, font=f, fill=(255, 255, 255, 255))
        y += 70
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 0.45)
    shadow = Image.new("RGBA", (W, H), (40, 5, 0, 0)); shadow.putalpha(sh)
    return Image.alpha_composite(shadow, lay).rotate(-2.0, resample=Image.BICUBIC, center=(W / 2, H * 0.27))


def hook_frames(laptop, frames):
    bg = cover(laptop.convert("RGB"), W, H)
    quad = screen_quad(bg)
    page, bar, row = gallery(frames)
    vw = page.width
    vh = round(vw * ((quad[3][1] - quad[0][1]) / max(quad[1][0] - quad[0][0], 1)))
    cap = caption_layer()
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(quad, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.8))
    coeffs = persp_coeffs(quad, [(0, 0), (vw, 0), (vw, vh), (0, vh)])
    n = round(CUTS[0] * FPS)
    for i in range(n):
        t = i / FPS
        k = sum(1 for s in SCROLL_AT if t >= s + 0.15)        # finished bursts
        part = 0.0
        for s in SCROLL_AT:
            if s <= t < s + 0.15:                              # a 0.15 s ease-out flick per burst
                u = (t - s) / 0.15; part = 1 - (1 - u) ** 3
        off = (k + part) * row * 0.5                           # half a row per flick
        off = min(off, page.height - vh)
        view = page.crop((0, round(off), vw, round(off) + vh))
        warped = view.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
        # the screen's own glow and the room's light: lift blacks slightly, keep it a touch soft
        warped = Image.blend(warped, Image.new("RGB", (W, H), (30, 10, 6)), 0.08)
        fr = bg.copy(); fr.paste(warped, (0, 0), mask)
        fr = Image.alpha_composite(fr.convert("RGBA"), cap).convert("RGB")
        yield fr


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("stills"); ap.add_argument("out"); ap.add_argument("--audio")
    a = ap.parse_args()
    for sub in ("feed", "story"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    tri = triptych(a.stills); tri.save(f"{a.out}/C6-triptych.jpg", quality=94)
    full = {n: (tri if n == "C6-triptych" else still(a.stills, n)) for n in ORDER}
    story = {n: cover(im, W, H) for n, im in full.items()}
    for i, n in enumerate(ORDER, 1):
        story[n].save(f"{a.out}/story/{i:02d}-{n}.jpg", quality=94)
        cover(full[n], 1080, 1440).save(f"{a.out}/feed/{i:02d}-{n}.jpg", quality=94)
    g = Image.new("RGB", (3 * 1080 + 2 * 12, 3 * 1440 + 2 * 12), (255, 255, 255))
    for i, n in enumerate(ORDER):
        r, c = divmod(i, 3); g.paste(cover(full[n], 1080, 1440), (c * 1092, r * 1452))
    g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(f"{a.out}/grid.jpg", quality=92)

    enc = lambda path, extra=[]: subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         *extra, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path],
        stdin=subprocess.PIPE)
    p = enc(f"{a.out}/hook.mp4")
    for fr in hook_frames(clean("H0-laptop", Image.open(f"{a.stills}/H0-laptop.png").convert("RGB")), [full[n] for n in ORDER]):
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

    # the reel: hook, then hard cuts on the reference's cut times
    tmp = f"{a.out}/_stills.mp4"
    p = enc(tmp)
    for n, (t0, t1) in zip(ORDER, zip(CUTS, CUTS[1:])):
        b = story[n].tobytes()
        for _ in range(round(t1 * FPS) - round(t0 * FPS)):
            p.stdin.write(b)
    p.stdin.close(); p.wait()
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{a.out}/hook.mp4", "-i", tmp]
    if a.audio:
        cmd += ["-i", a.audio]
    cmd += ["-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]"]
    if a.audio:
        cmd += ["-map", "2:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            f"{a.out}/summer-scoop.mp4"]
    subprocess.run(cmd, check=True)
    os.remove(tmp)
    print("done:", a.out)


if __name__ == "__main__":
    main()
