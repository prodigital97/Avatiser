#!/usr/bin/env python3
"""Olivia "Forgot something?" reel for BBD Vadodara 2027 (1080x1920, 30 fps).

Usage: python3 build.py WORK OUT.mp4 | --still 1,5.2 OUT.jpg | --mix-only (keeps OUT.mp4's picture)
WORK: clips/{open,leave,lift,back}.mp4, audio/{music,sfx}.wav, c4.png (tube cutout), logo.png (black logo), bbd.png.
"""
import os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FPS, W, H = 30, 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "../../fonts/")
# label, clip in-point (s), length on the timeline (s), speed
SHOTS = [("open", .3, 1.6, 1), ("leave", .3, 2.4, 1), ("lift", .2, 3.5, 1), ("back", .2, 2.0, 1)]
CARD_LEN = 3.0
exec(open(os.path.join(HERE, "edit.cfg.py")).read()) if os.path.exists(os.path.join(HERE, "edit.cfg.py")) else None
T0 = np.cumsum([0] + [s[2] for s in SHOTS]); CARD = float(T0[-1]); DUR = CARD + CARD_LEN; NF = round(DUR * FPS)
rng = np.random.default_rng(7); GR = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .9) for _ in range(6)]
def ease(t): t = min(1., max(0., t)); return 1 - (1 - t) ** 3
def serif(s, it=False): return ImageFont.truetype(FD + f"instrumentserif/InstrumentSerif-{'Italic' if it else 'Regular'}.ttf", s)
def inter(w, s): return ImageFont.truetype(FD + f"inter/Inter-{w}.otf", s)
def fade(im, a): x = np.asarray(im).copy(); x[..., 3] = (x[..., 3] * min(1, max(0, a))).astype(np.uint8); return Image.fromarray(x, "RGBA")

def load(work, label):
    c = cv2.VideoCapture(f"{work}/clips/{label}.mp4"); f = c.get(5); o = []
    while True:
        ok, im = c.read()
        if not ok: break
        o.append(im)
    return o, f

def lift_doors(im, t):
    """Two dark, defocused steel doors slide away at the start of the lift shot."""
    k = 1 - (1 - min(1, max(0, (t + .06) / .62))) ** 2.2
    if k >= 1: return im
    gap = k * (W / 2 + 90); x = np.abs(np.arange(W, dtype=np.float32) - W * .5); a = np.clip((x - gap) / 46 + .5, 0, 1); a = a * a * (3 - 2 * a)
    edge = np.exp(-((x - gap - 40) / 16) ** 2) * 34; door = np.stack([14 + edge * .95, 13 + edge * .98, 14 + edge], 1)[None]
    return (im * (1 - a)[None, :, None] + door * a[None, :, None]).astype(np.uint8)

def grade(im, i):
    f = im.astype(np.float32) / 255; g = (GR[i % 6] * .016)[..., None]; l = f.mean(2, keepdims=True)
    f = f * .965 + .014 * np.array([.9, 1, 1.1], np.float32) + g * (1 - .6 * l); return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def text(d, y, s, font, fill, sp=0):
    w = sum(font.getlength(c) + sp for c in s) - sp; x = (W - w) / 2
    if not sp: d.text((x, y), s, font=font, fill=fill); return
    for c in s: d.text((x, y), c, font=font, fill=fill); x += font.getlength(c) + sp

class Card:
    INK, CORAL = (42, 30, 26, 255), (173, 84, 66, 255)
    def __init__(s, work):
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None]; top, bot = np.array([240, 232, 221.]), np.array([214, 200, 184.])
        bg = top + (bot - top) * y[..., None]; bg = bg - (np.clip(np.hypot(x * .8, (y - .45) * 1.3) - .5, 0, 1) * 30)[..., None]
        led = np.clip((np.arange(H) - 1090) / 26, 0, 1)[:, None, None]; bg = bg * (1 - led) + (np.array([226, 214, 200.]) - 16 * np.clip((np.arange(H) - 1090) / 830, 0, 1)[:, None, None]) * led
        s.bg = np.clip(bg, 0, 255).astype(np.uint8)
        t = Image.open(f"{work}/c4.png").convert("RGBA"); t = t.crop(t.getbbox()); h = 600; s.tube = t.resize((round(t.width * h / t.height), h), Image.LANCZOS)
        lg = Image.open(f"{work}/logo.png").convert("RGBA"); a = np.asarray(lg).astype(np.float32); al = a[..., 3] * (255 - a[..., :3].mean(2)) / 255
        m = Image.fromarray(np.clip(al, 0, 255).astype(np.uint8)); m = m.crop(m.getbbox()); lw = 330; m = m.resize((lw, round(m.height * lw / m.width)), Image.LANCZOS); s.logo = Image.new("RGBA", m.size, s.INK); s.logo.putalpha(m)
        b = np.asarray(Image.open(f"{work}/bbd.png").convert("RGB")).astype(np.float32); al = np.clip((225 - b.min(2)) * 1.9, 0, 255); im = np.dstack([b, al]).astype(np.uint8); s.bbd = Image.fromarray(im, "RGBA"); bw = 220; s.bbd = s.bbd.resize((bw, round(s.bbd.height * bw / s.bbd.width)), Image.LANCZOS)
    def frame(s, t):
        base = Image.fromarray(s.bg).convert("RGBA")
        def layer(fn, st, dy=26):
            a = ease((t - st) / .4)
            if a <= 0: return
            l = Image.new("RGBA", (W, H)); fn(l); l = l.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -(1 - a) * dy)); base.alpha_composite(fade(l, a))
        x, y = (W - s.tube.width) // 2, 1205 - s.tube.height; drop = 1 - ease(t / .22)
        sh = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(sh); d.ellipse((x - 10, 1184, x + s.tube.width + 60, 1224), fill=(60, 40, 28, int(120 * (1 - drop)))); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
        base.alpha_composite(s.tube, (x, int(y - drop * 420)))
        layer(lambda l: text(ImageDraw.Draw(l), 190, "Forgot something?", serif(140, True), s.CORAL), .12)
        layer(lambda l: l.alpha_composite(s.logo, ((W - s.logo.width) // 2, 385)), .3)
        def info(l):
            d = ImageDraw.Draw(l); text(d, 1268, "Visit Olivia at Vadodara 2027", serif(80), s.INK); text(d, 1378, "6 & 7 JANUARY 2027", inter("SemiBold", 32), s.CORAL, 3)
            text(d, 1432, "Regenta Inn by Royal Orchid Hotels, Sayajiganj", inter("Medium", 30), s.INK); l.alpha_composite(s.bbd, ((W - s.bbd.width) // 2, 1500))
        layer(info, .5, 18)
        return cv2.cvtColor(np.asarray(base.convert("RGB")), cv2.COLOR_RGB2BGR)

def frames(work, want=None):
    C, cur = Card(work), (None, None, None)
    for i in (range(NF) if want is None else want):
        t = i / FPS
        if t >= CARD - 1e-6: im = C.frame(t - CARD)
        else:
            k = int(np.searchsorted(T0, t + 1e-6, side="right") - 1); l, ss, _, sp = SHOTS[k]
            if cur[0] != l: cur = (l, *load(work, l))
            im = cur[1][min(len(cur[1]) - 1, round((ss + (t - T0[k]) * sp) * cur[2]))]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
            if l == "lift": im = lift_doors(im, t - T0[k])
            im = cv2.addWeighted(im, 1.25, cv2.GaussianBlur(im, (0, 0), 1.6), -.25, 0)
        yield grade(im, i)

def mix(work, out):
    import runpy; return runpy.run_path(os.path.join(HERE, "mix.py"))["mix"](work, out, SHOTS, T0, CARD, DUR)

if __name__ == "__main__":
    work, out = sys.argv[1].rstrip("/"), sys.argv[2]
    if out == "--still":
        ts = [round(float(x) * FPS) for x in sys.argv[3].split(",")]; cv2.imwrite(sys.argv[4], np.hstack([cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA) for f in frames(work, ts)])); sys.exit()
    pic = out + ".pic.mp4"
    if "--mix-only" not in sys.argv:
        p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart".split() + [pic], stdin=subprocess.PIPE)
        for f in frames(work): p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait()
    mix(work, out + ".wav"); subprocess.run(f"ffmpeg -v error -y -i {pic} -i {out}.wav -c:v copy -c:a aac -b:a 256k -t {DUR} -movflags +faststart {out}".split(), check=True); print("done", DUR, NF)
