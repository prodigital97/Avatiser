#!/usr/bin/env python3
"""Olivia four-step routine reel for BBD Vadodara 2027 (44.9 s, 1080x1920, 30 fps).

Usage: python3 -I build.py WORK_DIR OUT.mp4 [--still 12.5,30 OUT.jpg]
WORK_DIR: clips/*.mp4 (Muse Video 2), audio/{la1,la2,lj}.mp3, vo1.wav, mu1.wav, gfx/c1..c4.png (cutouts),
prod/logo-new-des.png (black logo), bbd.png.
Talking clips start at 0 because their lips follow the voice slices from frame one.
"""
import os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H, DUR = 30, 1080, 1920, 44.9
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "../../fonts/")
BEAT, PHASE = 0.49125 / 2, 0.2045                       # half-beat grid of music take 1
TP = 1.07                                               # tempo of the routine voice lines
# label, clip in-point (s), planned start on the timeline (s), snap to the beat grid
SHOTS = [("a1", 0, 0, 0), ("a2", 0, 4.55, 0), ("b", .3, 10.75, 1), ("c", .4, 12.35, 1), ("d", 1.1, 14.1, 1),
         ("e", 1.45, 14.95, 1), ("e2", .6, 17.3, 1),
         ("f1", .8, 18.15, 1), ("f2", .9, 19.1, 1), ("f3", .4, 20.0, 1), ("f4", 1.0, 20.8, 1), ("f5", .1, 21.55, 1), ("f6", 2.25, 22.3, 1),
         ("g1", 1.0, 23.1, 1), ("g2", 2.35, 24.35, 1), ("g3", 1.2, 25.2, 1), ("g4", 1.4, 26.0, 1),
         ("h1", 1.2, 26.85, 1), ("h2", .75, 28.1, 1), ("h3", .9, 29.3, 1), ("h4", .3, 30.5, 1), ("h5", .95, 31.6, 1),
         ("i1", 1.7, 32.75, 1), ("i2", .7, 34.0, 1), ("i3", .72, 34.95, 1), ("i4", .9, 35.85, 1), ("i5", .8, 36.65, 1),
         ("j", 0, 37.5, 0)]
CARD = 41.35
# voice: file, in, out, timeline start, tempo
VO = [("la1.mp3", 0, 4.55, 0, 1), ("la2.mp3", 0, 6.2, 4.55, 1), ("vo1.wav", 11.62, 13.95, 10.9, 1),
      ("vo1.wav", 14.6, 20.2, 17.35, TP), ("vo1.wav", 20.7, 25.0, 22.95, TP), ("vo1.wav", 25.08, 31.5, 26.95, TP),
      ("vo1.wav", 31.75, 36.5, 32.95, TP), ("lj.mp3", 0, 6.16, 37.5, 1)]
# captions: start, end, lines, centre x, top y, size, tilt
CAPS = [(1.5, 4.45, ["Too many products? 😵‍💫"], 540, 1330, 84, 0),
        (7.35, 9.25, ["Just 4 steps ✨"], 540, 1420, 92, 0),
        (9.45, 10.7, ["Let's go! 🙌"], 300, 330, 96, 8),
        (10.95, 12.3, ["Hydration break 💧"], 540, 1420, 88, 0),
        (18.3, 21.5, ["Purifying", "Face Wash 💚"], 360, 1520, 92, 0),
        (21.65, 23.05, ["Fresh skin 🫧"], 700, 1440, 92, 0),
        (23.35, 26.8, ["Clear Boost Serum 🌿"], 540, 230, 92, 0),
        (27.1, 32.6, ["Pink Strobe Cream 💗", "Prime. Moisturise. Glow."], 540, 1440, 84, 0),
        (33.0, 34.8, ["Ultra", "Protect++ 🧡"], 262, 1480, 80, 0),
        (35.9, 37.45, ["SPF 50 ☀️", "Daily sun protection"], 540, 1470, 88, 0),
        (37.8, 39.9, ["Simple skincare that works 🤍"], 540, 215, 80, 0)]


def snap(t): return PHASE + round((t - PHASE) / BEAT) * BEAT
TL = [(l, ss, round((snap(t) if s else t) * FPS)) for l, ss, t, s in SHOTS]
NF = round(DUR * FPS)
START = {l: f / FPS for l, _, f in TL}


def rc(size, wght=800):
    f = ImageFont.truetype(FD + "robotocondensed/RobotoCondensed.ttf", size); f.set_variation_by_axes([wght]); return f
def inter(w, s): return ImageFont.truetype(f"{FD}inter/Inter-{w}.otf", s)
EMO = next(ImageFont.truetype(f, s) for f, s in (("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109), ("C:/Windows/Fonts/seguiemj.ttf", 109), ("/System/Library/Fonts/Apple Color Emoji.ttc", 160)) if os.path.exists(f))
def ease(t): t = min(1., max(0., t)); return 1 - (1 - t) ** 3
def back(t):
    t = min(1., max(0., t)); c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def fade(im, a):
    if a >= 1: return im
    x = np.asarray(im).copy(); x[..., 3] = (x[..., 3] * max(0, a)).astype(np.uint8); return Image.fromarray(x, "RGBA")


def is_emo(c): return ord(c) >= 0x2600
def emoji(s, px):
    im = Image.new("RGBA", (300, 160)); ImageDraw.Draw(im).text((10, 10), s, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((round(im.width * px / im.height), px), Image.LANCZOS)


def glyphs(line, f):
    """[(glyph or emoji layer, x)], width. Emoji sequences stay whole."""
    out, x, i = [], 0, 0
    while i < len(line):
        if is_emo(line[i]):
            k = i
            while k < len(line) and (is_emo(line[k]) or line[k] in "\u200d\ufe0f"): k += 1
            e = emoji(line[i:k], round(f.size * .86)); out.append((e, x)); x += e.width + 6; i = k
        else:
            out.append((line[i], x)); x += f.getlength(line[i]) - 1; i += 1
    return out, x


def caption(lines, cx, y, size, tilt, t, left):
    """White condensed type, soft shadow, letters popping in one after another; quick fade out."""
    f = rc(size); lay = Image.new("RGBA", (W, H)); sh = Image.new("RGBA", (W, H)); n = 0
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for r, line in enumerate(lines):
        g, w = glyphs(line, f); x0 = cx - w / 2; yy = y + r * round(size * 1.08)
        for c, x in g:
            a = ease((t - n * .022) / .12); n += 1
            if a <= 0: continue
            dy = (1 - a) * 22
            if isinstance(c, str):
                ds.text((x0 + x, yy + dy + 4), c, font=f, fill=(0, 0, 0, int(190 * a)))
                d.text((x0 + x, yy + dy), c, font=f, fill=(255, 255, 255, int(255 * a)))
            else:
                lay.alpha_composite(fade(c, a), (int(x0 + x), int(yy + dy + size * .2)))
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), sh.filter(ImageFilter.GaussianBlur(3)))
    out = Image.alpha_composite(out, lay)
    if tilt: out = out.rotate(tilt, Image.BICUBIC, center=(cx, y + size / 2))
    return fade(out, left / .1)


# ---------- overlays ----------
def moon(d, x, y, c): d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=c); d.ellipse((x - 6, y - 26, x + 30, y + 10), fill=(0, 0, 0, 0))
def sun(d, x, y, c):
    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=c)
    for k in range(8):
        a = k * np.pi / 4; d.line((x + 17 * np.cos(a), y + 17 * np.sin(a), x + 24 * np.cos(a), y + 24 * np.sin(a)), fill=c, width=5)
def drop(d, x, y, c): d.ellipse((x - 16, y - 8, x + 16, y + 24), fill=c); d.polygon([(x - 14, y + 2), (x, y - 27), (x + 14, y + 2)], fill=c)
def case(d, x, y, c): d.rounded_rectangle((x - 22, y - 12, x + 22, y + 20), 6, fill=c); d.rounded_rectangle((x - 10, y - 22, x + 10, y - 8), 4, outline=c, width=5)


def focus_menu(frame, t):
    """Phone-style focus list slides in; 'Skincare time' gets tapped and turns on."""
    rows = [("Do not disturb", moon), ("Skincare time", drop), ("Morning", sun), ("Work", case)]
    a = ease(t / .22); im = Image.fromarray(frame); bl = im.filter(ImageFilter.GaussianBlur(22))
    dark = Image.blend(im, Image.new("RGB", (W, H), (30, 26, 24)), .28 * a); base = dark.convert("RGBA")
    f, f2 = inter("SemiBold", 42), inter("Medium", 28)
    for i, (name, icon) in enumerate(rows):
        ai = ease((t - .05 * i) / .25)
        if ai <= 0: continue
        on = i == 1 and t > .82; press = 1 - .05 * max(0, 1 - abs(t - .82) / .1) if i == 1 else 1
        w, h = round(700 * press), round(124 * press); x, y = (W - w) // 2, round(250 + i * 148 + (1 - ai) * 60 + (124 - h) / 2)
        m = Image.new("L", (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=round(255 * ai))
        glass = Image.blend(bl.crop((x, y, x + w, y + h)), Image.new("RGB", (w, h), (255, 255, 255) if on else (70, 64, 60)), .9 if on else .5)
        base.paste(glass, (x, y), m)
        ic = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ic); col = (0, 150, 160, 255) if on else (255, 255, 255, 255)
        cy = y + h // 2; icon(d, x + 74, cy, col)
        d.text((x + 130, cy - (25 if not on else 42)), name, font=f, fill=(28, 28, 30, 255) if on else (255, 255, 255, 255))
        if on: d.text((x + 131, cy + 10), "On", font=f2, fill=(90, 90, 95, 255))
        else: [d.ellipse((x + w - 92 + 18 * k, cy - 4, x + w - 84 + 18 * k, cy + 4), fill=(255, 255, 255, 220)) for k in range(3)]
        base = Image.alpha_composite(base, fade(ic, ai))
    return np.asarray(base.convert("RGB"))


def shadowed(im, blur=16, op=95, dy=14):
    p = 60; lay = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p)); a = Image.new("L", lay.size); a.paste(im.getchannel("A"), (p, p + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * op // 255); s = Image.new("RGBA", lay.size, (40, 25, 15, 0)); s.putalpha(a)
    s.alpha_composite(im, (p, p)); return s


def packs(work, unit):
    """Cutouts at their true relative heights (cm x unit): 15, 9.5, 12, 12."""
    out = []
    for i, cm in ((1, 15), (2, 9.5), (3, 12), (4, 12)):
        im = Image.open(f"{work}/gfx/c{i}.png"); h = round(cm * unit); out.append(im.resize((round(im.width * h / im.height), h), Image.LANCZOS))
    return out


def popups(base, P, t):
    xs, base_y = [250, 455, 632, 822], 575
    for i, p in enumerate(P):
        k = (t - i * .14) / .32
        if k <= 0: continue
        s = max(.02, back(k)); ang = [9, -5, 6, -9][i] * (1 + .25 * np.sin(4 * t + i)); bob = 6 * np.sin(5 * t + 1.3 * i)
        q = shadowed(p); q = q.resize((max(1, round(q.width * s)), max(1, round(q.height * s))), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=True)
        cy = base_y - p.height / 2 + [0, -30, 0, -22][i]; lay = Image.new("RGBA", (W, H)); lay.paste(q, (round(xs[i] - q.width / 2), round(cy - q.height / 2 + bob))); base = Image.alpha_composite(base, lay)
    return base


def sparkle(base, x, y, t):
    if not 0 < t < .7: return base
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); g = ease(t / .35); a = int(255 * (1 - max(0, t - .35) / .35))
    for k in (0, 1, 2, 6, 7, 8):
        th = np.pi * (1.02 + .96 * k / 8); r0, r1 = 150 + 70 * g, 150 + 120 * g
        d.line((x + r0 * np.cos(th), y + r0 * np.sin(th), x + r1 * np.cos(th), y + r1 * np.sin(th)), fill=(255, 255, 255, a), width=8)
    return Image.alpha_composite(base, lay)


NECK = np.float32([(-20, -20), (60, -20), (85, 60), (95, 90), (70, 170), (45, 190), (20, 160), (-5, 90)])
def fix_neck(v, i):
    """h1: remove small white specks the render left on her throat, only inside a patch that follows the neck (frame i of the shot)."""
    ax = np.interp(i, (0, 14, 28, 43), (155, 195, 218, 218)); ay = np.interp(i, (0, 14, 28, 43), (215, 235, 245, 250))
    poly = (np.float32([280, 860]) + 1.25 * (NECK + np.float32([ax, ay]))).astype(np.int32)
    zone = np.zeros((H, W), np.uint8); cv2.fillPoly(zone, [poly], 1); x0, y0 = poly.min(0) - 50; x1, y1 = poly.max(0) + 50
    roi = v[y0:y1, x0:x1]; g = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY); s = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)[..., 1].astype(int)
    m = ((g.astype(int) - cv2.medianBlur(g, 61) > 7) & (cv2.medianBlur(s.astype(np.uint8), 61) - s > 10)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((13, 13), np.uint8)) & zone[y0:y1, x0:x1]
    fill = cv2.inpaint(roi, m, 9, cv2.INPAINT_TELEA); k = np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5), 0, 1)[..., None]
    out = v.copy(); out[y0:y1, x0:x1] = (roi * (1 - k) + fill * k).astype(np.uint8); return out


# ---------- end card ----------
def tinted(path, col, w):
    im = Image.open(path).convert("RGBA"); im = im.crop(im.getchannel("A").getbbox()); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    s = Image.new("RGBA", im.size, col + (0,)); s.putalpha(im.getchannel("A")); return s
def dark_on_light(path, col, w):
    im = Image.open(path).convert("L"); a = np.asarray(im).astype(float); al = np.clip((np.percentile(a, 90) - 14 - a) / 120, 0, 1)
    im = Image.fromarray(np.dstack([np.full(a.shape + (3,), col, float), al * 255]).astype(np.uint8), "RGBA"); return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
def txt(s, f, col):
    bb = f.getbbox(s); im = Image.new("RGBA", (int(f.getlength(s)) + 6, bb[3] + 12)); ImageDraw.Draw(im).text((2, 0), s, font=f, fill=col); return im


INK, TEAL, SOFT = (34, 32, 36, 255), (0, 143, 155, 255), (98, 92, 92, 255)
def build_card(work):
    L = []
    def add(im, y, delay, x=None, rise=30): L.append((im, (W - im.width) // 2 if x is None else x, y, delay, rise))
    add(tinted(f"{work}/prod/logo-new-des.png", INK[:3], 470), 190, .0)
    add(txt("Visit Olivia at", rc(84, 600), INK), 468, .08)
    add(txt("Vadodara 2027", rc(158, 800), TEAL), 556, .16)
    pill = Image.new("RGBA", (640, 104)); d = ImageDraw.Draw(pill); per = []
    r = 50; n = 46                                                    # dashed outline, drawn along the pill path
    path = [(r + k, 3) for k in range(0, 540, 2)] + [(590 + 49 * np.sin(a), 52 - 49 * np.cos(a)) for a in np.linspace(0, np.pi, 78)] + \
           [(590 - k, 101) for k in range(0, 540, 2)] + [(50 - 49 * np.sin(a), 52 + 49 * np.cos(a)) for a in np.linspace(0, np.pi, 78)]
    for k in range(0, len(path) - 8, 16): d.line(path[k:k + 9], fill=INK, width=5)
    f = rc(58, 700); s = "6 & 7 January 2027"; d.text(((640 - f.getlength(s)) / 2, 16), s, font=f, fill=INK); add(pill, 770, .26)
    add(txt("Regenta Inn by Royal Orchid Hotels", rc(46, 600), INK), 906, .34); add(txt("Sayajiganj, Vadodara", rc(46, 500), SOFT), 962, .36)
    P = [shadowed(p, 18, 70, 16) for p in packs(work, 27)]; gap = 6; tot = sum(p.width - 120 for p in P) + 3 * 34; x = (W - tot) // 2
    for i, p in enumerate(P):
        L.append((p, x - 60, 1530 - p.height + 60, .42 + .08 * i, 60)); x += p.width - 120 + 34
    add(dark_on_light(f"{work}/bbd.png", (44, 14, 74), 330), 1600, .62)
    return L


def card(L, t):
    yy = np.linspace(0, 1, H)[:, None, None]; bg = np.array([255, 252, 247.]) * (1 - yy) + np.array([252, 238, 224.]) * yy
    im = Image.fromarray(np.repeat(bg, W, 1).astype(np.uint8)).convert("RGBA")
    for lay, x, y, dl, rise in L:
        a = ease((t - dl) / .38)
        if a > 0:
            z = Image.new("RGBA", (W, H)); z.paste(fade(lay, a), (x, round(y + rise * (1 - a)))); im = Image.alpha_composite(im, z)
    return np.asarray(im.convert("RGB")).astype(np.float32)


# ---------- picture ----------
def clip_frames(work, name, ss, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss}", "-i", f"{work}/clips/{name}.mp4", "-vf",
                          f"fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.45:5:5:0", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(v) < n: print(f"  {name}: {n - len(v)} frames short, holding the last"); v = np.concatenate([v, np.repeat(v[-1:], n - len(v), 0)])
    return v


def frames(work, want=None):
    LC = build_card(work); PK = packs(work, 27); wl = tinted(f"{work}/prod/logo-new-des.png", INK[:3], 540)
    logo_t = START["a2"] + 1.55                                        # on "four Olivia products"
    for i, (name, ss, f0) in enumerate(TL):
        f1 = TL[i + 1][2] if i + 1 < len(TL) else NF
        if want is not None and not any(f0 <= w < f1 for w in want): continue
        vis = min(f1, round((CARD + .35) * FPS)) if name == "j" else f1
        fr = clip_frames(work, name, ss, vis - f0)
        for f in range(f0, f1):
            if want is not None and f not in want: continue
            t, k = f / FPS, (f - f0) / FPS
            v = fr[min(f - f0, len(fr) - 1)]
            if name == "h1": v = fix_neck(v, f - f0)
            z = 1 + .045 * (1 - ease(k / .22)) if i and name not in ("a2", "j") else 1   # tiny settle on each cut
            if z > 1.001: v = cv2.warpAffine(v, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            if name == "c" and k > .3: v = focus_menu(v, k - .3)
            im = Image.fromarray(v).convert("RGBA")
            if name == "e": im = popups(im, PK, k - .85)
            if name == "e2": im = sparkle(im, 345, 330, k - .05)
            if name == "a2" and logo_t < t < logo_t + 1.15:
                a = ease((t - logo_t) / .15) * min(1, (logo_t + 1.15 - t) / .1); im.alpha_composite(fade(wl, a), ((W - wl.width) // 2, 215 + round(20 * (1 - a))))
            for (a, b, lines, cx, y, size, tilt) in CAPS:
                if a <= t < b: im = Image.alpha_composite(im, caption(lines, cx, y, size, tilt, t - a, b - t))
            out = np.asarray(im.convert("RGB"))
            if t >= CARD:
                m = ease((t - CARD) / .35); out = np.clip(out * (1 - m) + card(LC, t - CARD) * m, 0, 255).astype(np.uint8)
            yield f, out


# ---------- sound ----------
SR = 48000
def load(p, a=0, b=None, tempo=1):
    af = f"atrim={a}:{b if b else 999},asetpts=PTS-STARTPTS" + (f",atempo={tempo}" if tempo != 1 else "")
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def put(bus, x, t, g=1):
    s = round(t * SR); n = min(len(x), len(bus) - s); bus[s:s + n] += x[:n] * g
def box(x, k):
    """Centred moving average, same length."""
    c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x.astype(float), np.zeros(k - 1 - k // 2)])); return (c[k:] - c[:-k]) / k
def pop(f0=520, f1=980, d=.09):
    t = np.arange(int(d * SR)) / SR; f = f0 + (f1 - f0) * t / d; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38) * np.minimum(1, t / .002); return np.repeat(y[:, None], 2, 1).astype(np.float32)
def whoosh(d=.32):
    r = np.random.default_rng(3).normal(size=int(d * SR)); r = np.convolve(r, np.ones(18) / 18, "same"); t = np.linspace(0, 1, len(r)); return np.repeat((r * np.sin(np.pi * t) ** 2)[:, None], 2, 1).astype(np.float32)


def mix(work, path):
    n = round(DUR * SR); vo = np.zeros((n, 2), np.float32); mu = np.zeros_like(vo); fx = np.zeros_like(vo)
    for f, a, b, t, tp in VO:
        x = load(f"{work}/audio/{f}", a, b, tp).copy(); r = int(.012 * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]; put(vo, x, t)
    put(mu, load(f"{work}/audio/mu1.wav"), 0)
    env = np.abs(vo).max(1); env = box(env, 2400); act = np.clip(env / .03, 0, 1); k = int(.25 * SR); act = box(act, k)
    rms = lambda x: np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean())
    vo *= .11 / rms(vo); mu *= .11 / rms(mu); mu *= (.62 - .40 * act)[:, None]          # duck the music under the voice
    for i in range(4): put(fx, pop(480 + 70 * i, 900 + 110 * i), START["e"] + .85 + .14 * i, .20)
    put(fx, pop(900, 1300, .05), START["c"] + 1.12, .22); put(fx, whoosh(), START["c"] + .2, .5); put(fx, whoosh(), CARD - .08, .6); put(fx, pop(700, 1500, .12), START["e2"] + .05, .16)
    y = vo + mu + fx; r = int(.35 * SR); y[-r:] *= np.linspace(1, 0, r)[:, None]
    raw = path + ".f32"; y.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", raw, "-af", "acompressor=threshold=-16dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", str(SR), path], check=True); os.remove(raw)


def main():
    a = sys.argv[1:]; work = a[0]
    print(" ".join(f"{l}@{f / FPS:.2f}" for l, _, f in TL))
    if a[1] == "--still":
        want = [round(float(x) * FPS) for x in a[2].split(",")]; g = [Image.fromarray(x).resize((432, 768), Image.LANCZOS) for _, x in frames(work, want)]
        c = 6; s = Image.new("RGB", (c * 438, -(-len(g) // c) * 774), "white"); [s.paste(x, ((i % c) * 438, i // c * 774)) for i, x in enumerate(g)]; s.save(a[3], quality=90); return
    out = a[1]; wav = out + ".wav"
    part = a[a.index("--part") + 1] if "--part" in a else None        # "i/n": render one slice of the picture, joined by --join
    if "--join" in a:
        n = int(a[a.index("--join") + 1]); mix(work, wav); lst = out + ".txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(out)}.{i}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", out], check=True); return
    i, n = map(int, part.split("/")); f0, f1 = NF * i // n, NF * (i + 1) // n
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-threads", "2", "-pix_fmt", "yuv420p", "-video_track_timescale", "15360", f"{out}.{i}.mp4"], stdin=subprocess.PIPE)
    for _, x in frames(work, set(range(f0, f1))): enc.stdin.write(np.ascontiguousarray(x).tobytes())
    enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
