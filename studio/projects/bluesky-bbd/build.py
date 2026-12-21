#!/usr/bin/env python3
"""Bluesky × BBD Vadodara 2027 exhibitor announcement (12.8 s, 1080x1920, 30 fps).

Recreates the client's reference reel beat for beat: bottle tower drips and bursts into gel splashes,
splashes clear to reveal the Bluesky stall, brush close-up, client admires her nails, blue glitter
swirl into a black-and-gold "Official Nail Care Partner" poster.

Usage: python3 -I build.py WORK_DIR OUT.mp4 [--music music_v2.m4a]

WORK_DIR holds clips/bv0_hero.mp4 … bv3_admire.mp4 (Muse Video 2), edits/b_logo.png and
edits/b_products.png (nano-banana-2.1), bbd.png (BBD logo crop from the event poster) and
audio/<music> (Seed Audio 1.5). Cuts sit on music take 2: impact 1.52 s, 2.50 s, 4.47 s, 5.46 s,
break 6.0–6.6 s, poster hit 6.68 s.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H = 30, 1080, 1920
FD = os.path.join(os.environ.get("INTER_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../fonts/inter"), "")  # bundled Inter (studio/fonts/inter)
GOLD_D, GOLD_L = (178, 134, 60), (242, 212, 138)
GOLD = (222, 184, 104)
# clip, clip start (s), first frame, end frame
SHOTS = [("bv0_hero", 0.35, 0, 75),       # burst (clip 1.875 s) lands on the 1.52 s impact
         ("bv1_stall", 0.30, 75, 134),
         ("bv2_close", 0.50, 134, 164),
         ("bv3_admire", 0.25, 164, 200)]
WIPE0, CARD, END = 186, 200, 384


def font(w, s): return ImageFont.truetype(f"{FD}Inter-{w}.otf", s)
def ease(t): t = min(1.0, max(0.0, t)); return 1 - (1 - t) ** 3


def clip_frames(work, name, ss, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f"{work}/clips/{name}.mp4",
                          "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(v) < n: v = np.concatenate([v, np.repeat(v[-1:], n - len(v), 0)])
    return v


def zoom(a, s):
    """Centre zoom of an RGB array by factor s (>1 punches in)."""
    if abs(s - 1) < 1e-3: return a
    im = Image.fromarray(a); w, h = round(W / s), round(H / s)
    x, y = (W - w) // 2, (H - h) // 2
    return np.asarray(im.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS))


# ---------- end card layers ----------
def gold_grad(w, h):
    x = np.linspace(-1, 1, w)[None, :, None]
    t = 1 - np.abs(x) ** 1.4
    g = np.array(GOLD_D)[None, None] + (np.array(GOLD_L) - np.array(GOLD_D))[None, None] * t
    return np.repeat(g, h, 0).astype(np.uint8)


def pill(w, h, text, f, fill="gold", tcol=(28, 20, 8), outline=None):
    lay = Image.new("RGBA", (w, h))
    mask = Image.new("L", (w, h)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255)
    if fill == "gold":
        lay.paste(Image.fromarray(gold_grad(w, h)), (0, 0), mask)
    elif fill is not None:
        lay.paste(Image.new("RGBA", (w, h), fill), (0, 0), mask)
    d = ImageDraw.Draw(lay)
    if outline: d.rounded_rectangle((1, 1, w - 2, h - 2), h // 2, outline=outline, width=3)
    tw = d.textlength(text, font=f); bb = f.getbbox(text)
    d.text(((w - tw) / 2, (h - (bb[3] + bb[1])) / 2), text, font=f, fill=tcol)
    return lay


def text_layer(text, f, col, track=0):
    tw = sum(f.getlength(c) for c in text) + track * (len(text) - 1)
    bb = f.getbbox(text); lay = Image.new("RGBA", (int(tw) + 4, bb[3] + 6)); d = ImageDraw.Draw(lay); x = 0
    for c in text:
        d.text((x, 0), c, font=f, fill=col); x += f.getlength(c) + track
    return lay


def bluesky_lockup(path, h_icon=150):
    """Horizontal lockup (icon left, wordmark right) cut from the stacked hi-res redraw."""
    im = Image.open(path).convert("RGB"); a = np.asarray(im).astype(int)
    m = a.max(2) > 60; rows = np.where(m.any(1))[0]
    split = rows[np.argmax(np.diff(rows))] + 1          # biggest vertical gap = between icon and wordmark
    def crop(r0, r1):
        sub = m[r0:r1]; cols = np.where(sub.any(0))[0]; rr = np.where(sub.any(1))[0]
        return im.crop((cols.min(), r0 + rr.min(), cols.max() + 1, r0 + rr.max() + 1))
    icon, word = crop(rows.min(), split), crop(split, rows.max() + 1)
    icon = icon.resize((round(icon.width * h_icon / icon.height), h_icon), Image.LANCZOS)
    hw = round(h_icon * 0.42); word = word.resize((round(word.width * hw / word.height), hw), Image.LANCZOS)
    gap = round(h_icon * 0.22); out = Image.new("RGB", (icon.width + gap + word.width, h_icon))
    out.paste(icon, (0, 0)); out.paste(word, (icon.width + gap, (h_icon - hw) // 2))
    rgb = np.asarray(out).astype(float); al = np.clip(rgb.max(2) * 1.6 / 255, 0, 1)
    col = np.clip(rgb / np.maximum(al[..., None], 1e-3), 0, 255)
    return Image.fromarray(np.dstack([col, al * 255]).astype(np.uint8), "RGBA")


def white_logo(path, width):
    """Dark logo on a light ground -> white logo with alpha."""
    im = Image.open(path).convert("L"); a = np.asarray(im).astype(float)
    bg, ink = np.percentile(a, 97), np.percentile(a, 3)
    al = np.clip((bg - 28 - a) / max(1, bg - ink - 70), 0, 1)      # margin keeps the paper texture fully clear
    lay = Image.fromarray(np.dstack([np.full(a.shape + (3,), 255.0), al[..., None] * 255]).astype(np.uint8), "RGBA")
    return lay.resize((width, round(lay.height * width / lay.width)), Image.LANCZOS)


def badge(r=80):
    s = 2 * r + 8; lay = Image.new("RGBA", (s, s)); d = ImageDraw.Draw(lay); c = s / 2
    d.ellipse((4, 4, s - 4, s - 4), outline=GOLD + (255,), width=4)
    f1, f2, f3 = font("Bold", 54), font("Bold", 22), font("SemiBold", 25)
    w42, wnd = d.textlength("42", font=f1), d.textlength("ND", font=f2)
    x = c - (w42 + wnd + 2) / 2
    d.text((x, c - 58), "42", font=f1, fill="white"); d.text((x + w42 + 2, c - 52), "ND", font=f2, fill="white")
    we = d.textlength("EDITION", font=f3); d.text((c - we / 2, c + 8), "EDITION", font=f3, fill=GOLD + (255,))
    return lay


def products(path, w):
    im = Image.open(path).convert("RGB").resize((w, w), Image.LANCZOS)
    yy, xx = np.mgrid[0:w, 0:w] / w
    e = np.clip(np.minimum.reduce([xx / 0.16, (1 - xx) / 0.16, yy / 0.10, (1 - yy) / 0.16]), 0, 1)
    al = (e ** 1.5 * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([np.asarray(im), al]), "RGBA")


def card_background():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    g = np.exp(-(((xx - W / 2) / 700) ** 2 + ((yy - 420) / 330) ** 2))       # faint warm glow behind the logos only
    bg = np.stack([3 + 22 * g, 3 + 17 * g, 3 + 8 * g], -1)
    im = Image.fromarray(bg.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 22, W - 23, H - 23), 34, outline=(70, 66, 60), width=3)
    return im


def build_card(work):
    L = []   # (layer, x, y, delay frames, rise px)
    def add(lay, x, y, delay, rise=28): L.append((lay, x if x is not None else (W - lay.width) // 2, y, delay, rise))
    add(white_logo(f"{work}/bbd.png", 360), 70, 66, 4)
    add(badge(80), W - 70 - 168, 60, 4)
    add(pill(660, 66, "OFFICIAL NAIL CARE PARTNER", font("Bold", 31)), None, 286, 0)
    lk = bluesky_lockup(f"{work}/edits/b_logo.png", 150); add(lk, None, 384, 0, 18)
    add(text_layer("BBD VADODARA 2027", font("ExtraBold", 60), GOLD + (255,), 2), None, 566, 6)
    add(text_layer("Connecting Brands, Salons & Beauty Professionals", font("Regular", 33), (232, 228, 220, 255)), None, 642, 8)
    add(products(f"{work}/edits/b_products.png", 860), None, 690, 3, 50)
    add(pill(950, 78, "6 & 7 JANUARY 2027   |   10:00 AM – 6:00 PM", font("Bold", 38)), None, 1478, 10)
    add(pill(950, 70, "Regenta Inn by Royal Orchid Hotels, Sayajiganj, Vadodara", font("Medium", 31),
             fill=(16, 15, 14, 255), tcol=(245, 243, 238), outline=(96, 92, 86)), None, 1580, 12)
    add(pill(620, 66, "FREE REGISTRATION & ENTRY", font("Bold", 31), fill=(12, 11, 10, 255), tcol=GOLD,
             outline=GOLD), None, 1676, 14)
    rule = Image.new("RGBA", (880, 2), (90, 86, 80, 255)); add(rule, None, 1772, 15, 0)
    add(text_layer("www.beautybusinessdays.com  ·  @bbd.bizz", font("Regular", 32), (236, 233, 226, 255)), None, 1798, 16)
    add(text_layer("Visitor WhatsApp: +91 8451077267  |  +91 9821274541", font("Regular", 32), (236, 233, 226, 255)), None, 1848, 17)
    return card_background(), L


def render_card(bg, L, k, sparkle):
    im = bg.copy().convert("RGBA")
    for lay, x, y, delay, rise in L:
        a = ease((k - delay) / 12) if k >= 0 else 1.0
        if a <= 0: continue
        l = lay if a >= 1 else Image.fromarray((np.asarray(lay) * np.array([1, 1, 1, a])).astype(np.uint8), "RGBA")
        im.alpha_composite(l, (x, y + round(rise * (1 - a))))
    out = np.asarray(im.convert("RGB")).astype(float)
    # gold shimmer sweeping across the gold pills once the card has settled
    sw = (k - 40) / 26
    if 0 <= sw <= 1:
        xx = np.arange(W)[None, :] - (sw * (W + 600) - 300) + (np.arange(H)[:, None] * 0.35)
        band = np.exp(-(xx / 60) ** 2)[..., None]
        gold_mask = ((out[..., 0] > 150) & (out[..., 2] < out[..., 0] * 0.75))[..., None]
        out = out + band * gold_mask * 90
    # twinkling sparkles around the swatches and bottles
    for (sx, sy, ph, sz) in sparkle:
        v = max(0.0, np.sin((k + ph) / 5.0)) ** 6
        if v < 0.05: continue
        r = int(sz * (0.6 + v)); x0, y0 = sx - r, sy - r
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        star = (np.exp(-(np.abs(xx) * np.abs(yy)) / (0.18 * r)) * np.exp(-np.hypot(xx, yy) / (0.6 * r)) * v)[..., None]
        out[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1] += star * np.array([255, 240, 210])
    return np.clip(out, 0, 255).astype(np.uint8)


def swirl_mask(t):
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    dx, dy = xx - W / 2, yy - H * 0.47
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    R = ease(t) * 1250
    edge = R * (1 + 0.22 * np.sin(4 * (th + r / 260) - 9 * t))
    return r, edge


def main():
    a = sys.argv[1:]
    work, out = a[0], a[1]
    music = a[a.index("--music") + 1] if "--music" in a else "music_v2.m4a"
    rng = np.random.default_rng(7)
    bg, L = build_card(work)
    sparkle = [(int(rng.uniform(180, 900)), int(rng.uniform(760, 1420)), rng.uniform(0, 30), int(rng.uniform(10, 22)))
               for _ in range(14)]
    glitter = rng.random((H, W)) > 0.985
    dur = END / FPS
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", f"{work}/audio/{music}", "-filter_complex",
                            f"[1:a]apad,atrim=0:{dur},afade=t=out:st={dur - 0.5}:d=0.5,loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[a]",
                            "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur}",
                            "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for name, ss, f0, f1 in SHOTS:
        fr = clip_frames(work, name, ss, f1 - f0)
        for i, f in enumerate(range(f0, f1)):
            v = fr[i]
            if name == "bv0_hero" and f >= f1 - 4:          # punch through the splashes into the stall
                v = zoom(v, 1 + 0.06 * (f - (f1 - 4) + 1) ** 1.6)
            if name == "bv1_stall" and i < 8:
                v = zoom(v, 1 + 0.12 * (1 - ease(i / 8)))
            if f >= WIPE0:                                   # blue glitter swirl into the poster
                t = (f - WIPE0 + 1) / (CARD - WIPE0)
                r, edge = swirl_mask(t)
                card = render_card(bg, L, -1, []).astype(float)
                inside = (r < edge)[..., None]
                band = np.exp(-((r - edge) / 55) ** 2)[..., None]
                m = v.astype(float) * (1 - inside) + card * inside
                m = m + band * np.array([30, 90, 255]) * 0.9 + band * glitter[..., None] * np.array([200, 225, 255])
                v = np.clip(m, 0, 255).astype(np.uint8)
            enc.stdin.write(np.ascontiguousarray(v).tobytes())
    for f in range(CARD, END):
        enc.stdin.write(render_card(bg, L, f - CARD, sparkle).tobytes())
    enc.stdin.close(); enc.wait()
    print(out)


if __name__ == "__main__":
    main()
