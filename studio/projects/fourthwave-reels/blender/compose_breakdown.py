#!/usr/bin/env python3
"""Stack the IKONIC Blender-breakdown reel: viewport (clay) / final render / graph editor, then the end card.

Layout (1080x1920, black): clay panel 1080x608, final panel 1080x608, graph editor 1080x220, centred vertically.
Final frames are RGBA; they go over a grey studio gradient with a soft bloom. The product animation ends at
curves.json["anim_end"]; the last 6 frames before it ramp to white (the beam/heat flash) and the end card holds
to the end: flat viewport blue on top, white with the wordmark in the middle, the graph playhead still running.
Sound design is synthesised here (clicks on each lock, whooshes on the spin, the air/heat build, an impact on the
flash), so there's no third-party audio.

usage: python3 -I compose_breakdown.py dryer|straightener RENDER_DIR OUT.mp4
"""
import json, math, os, subprocess, sys, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, PH, GH = 1080, 608, 220
TOP = (1920 - 2 * PH - GH) // 2
FPS = 24
SR = 48000
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
CLAY_END_BLUE = (111, 158, 194)

PRODUCTS = {
    "dryer": {"line": "DYNAMITE", "sfx": [("click", 0.85), ("click", 1.25), ("shimmer", 1.2, 1.65), ("pop", 1.62),
                                          ("whoosh", 1.8, 2.6), ("whoosh", 2.55, 3.0), ("click", 3.0),
                                          ("air", 3.5, 4.75), ("impact", 4.8)]},
    "straightener": {"line": "PRO TITANIUM SHINE 3.0",
                     "sfx": [("click", 0.85), ("click", 1.2), ("click", 1.4), ("pop", 1.7), ("whoosh", 1.8, 2.6),
                             ("sizzle", 2.65, 3.6), ("snap", 3.6), ("air", 3.6, 4.75), ("impact", 4.8)]},
}


# ---------------------------------------------------------------- picture

def gradient():
    yy, xx = np.mgrid[0:PH, 0:W]
    d = np.sqrt(((xx - W * 0.3) / W) ** 2 + ((yy - PH * 0.2) / PH) ** 2 * 0.6)
    g = np.clip(1 - d * 1.25, 0, 1) ** 1.6
    return np.stack([g * 190 + 22, g * 196 + 24, g * 205 + 28], -1).astype(np.float32)


def bloom(img):
    """img float32 0-255: add a soft glow from the brightest areas (the beam, plate heat, highlights)."""
    lum = img.mean(-1, keepdims=True)
    bright = np.clip((img - 236) * 6 * (lum > 236), 0, 255).astype(np.uint8)
    small = Image.fromarray(bright).resize((W // 4, PH // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7))
    glow = np.asarray(small.resize((W, PH), Image.BILINEAR), np.float32)
    return np.clip(img + glow * 0.7, 0, 255)


def final_panel(path, bg):
    im = np.asarray(Image.open(path).convert("RGBA"), np.float32)
    a = im[..., 3:4] / 255.0
    return bloom(im[..., :3] * a + bg * (1 - a))


def end_card(product, k):
    """k: frames since the card started; wordmark eases in over 8 frames."""
    img = Image.new("RGB", (W, PH), (250, 250, 249))
    d = ImageDraw.Draw(img)
    t = min(1.0, k / 8.0)
    ease = 1 - (1 - t) ** 3
    col = tuple(int(250 - (250 - c) * ease) for c in (18, 18, 20))
    mark = ImageFont.truetype(INTER_B, 46)
    sub = ImageFont.truetype(INTER_M, 15)
    spaced(d, "IKONIC", mark, W // 2, PH // 2 - 14 + int((1 - ease) * 10), col, 9)
    spaced(d, PRODUCTS[product]["line"], sub, W // 2, PH // 2 + 30 + int((1 - ease) * 10), col, 5)
    return np.asarray(img, np.float32)


def spaced(d, s, font, cx, cy, col, track):
    widths = [d.textlength(ch, font=font) for ch in s]
    total = sum(widths) + track * (len(s) - 1)
    x = cx - total / 2
    for ch, w in zip(s, widths):
        d.text((x, cy), ch, font=font, fill=col, anchor="lm")
        x += w + track


class Graph:
    """Graph editor: the real F-curves, each normalised to the panel, XYZ coloured, with a moving playhead."""
    COLS = [(229, 92, 92), (129, 193, 75), (91, 143, 249), (226, 180, 60)]

    def __init__(self, curves_json, n_frames):
        c = json.load(open(curves_json))
        self.n = n_frames
        self.x0, self.x1 = 34, W - 18
        self.y0, self.y1 = 34, GH - 14
        S = 2
        img = Image.new("RGB", (W * S, GH * S), (43, 43, 43))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W * S, 24 * S], fill=(35, 35, 35))
        font = ImageFont.truetype(INTER_M, 11 * S)
        for fr in range(0, n_frames + 1, 12):
            x = self.fx(fr) * S
            d.line([x, 24 * S, x, GH * S], fill=(52, 52, 52), width=S)
            d.text((x, 12 * S), str(fr), font=font, fill=(150, 150, 150), anchor="mm")
        for y in np.linspace(self.y0, self.y1, 5):
            d.line([0, y * S, W * S, y * S], fill=(49, 49, 49), width=S)
        pts_all = []
        for cv in c["curves"]:
            v = np.array(cv["values"])
            lo, hi = v.min(), v.max()
            ys = self.y1 - (v - lo) / (hi - lo) * (self.y1 - self.y0)
            col = self.COLS[cv["index"] % 4]
            if cv["path"] != "rotation_euler" and cv["obj"] != "PRODUCT":
                col = tuple(int(x * 0.75 + 40) for x in col)
            pts = [(self.fx(i + 1) * S, y * S) for i, y in enumerate(ys)]
            d.line(pts, fill=col, width=2 * S, joint="curve")
            for kf in cv["keys"]:
                i = int(round(kf)) - 1
                if 0 <= i < len(ys):
                    pts_all.append((self.fx(kf) * S, ys[i] * S))
        for x, y in pts_all:
            d.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=(230, 230, 230), outline=(10, 10, 10), width=S)
        self.base = img.resize((W, GH), Image.LANCZOS)
        self.font = ImageFont.truetype(INTER_B, 12)

    def fx(self, fr):
        return self.x0 + (fr - 1) / (self.n - 1) * (self.x1 - self.x0)

    def frame(self, fr):
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        x = self.fx(fr)
        d.line([x, 24, x, GH], fill=(71, 114, 179), width=2)
        d.rounded_rectangle([x - 15, 4, x + 15, 21], 5, fill=(71, 114, 179))
        d.text((x, 12.5), str(fr), font=self.font, fill=(255, 255, 255), anchor="mm")
        return np.asarray(img, np.float32)


# ---------------------------------------------------------------- sound

def bandnoise(n, f_lo, f_hi, rng):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    X[(fr < f_lo) | (fr > f_hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


def sweep_noise(dur, f_from, f_to, rng, width=0.6):
    """Noise whose pass band sweeps from f_from to f_to: overlap-added windowed chunks."""
    n = int(dur * SR)
    out = np.zeros(n + 4096)
    hop, win = 1024, np.hanning(4096)
    for k, s in enumerate(range(0, n, hop)):
        t = s / max(n, 1)
        fc = f_from * (f_to / f_from) ** t
        out[s:s + 4096] += bandnoise(4096, fc * (1 - width / 2), fc * (1 + width / 2), rng) * win
    return out[:n] / (np.abs(out).max() + 1e-9)


def env(n, attack, release, shape=2.0):
    t = np.linspace(0, 1, n)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip((1 - t) / max(release, 1e-4), 0, 1)
    return (a * r) ** shape


def sfx(kind, rng, dur=None):
    if kind in ("click", "snap"):
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        f0 = 3400 if kind == "click" else 1900
        tone = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 90) + 0.6 * np.sin(2 * np.pi * f0 * 1.7 * t) * np.exp(-t * 140)
        body = bandnoise(n, 1500, 9000, rng) * np.exp(-t * 160)
        low = np.sin(2 * np.pi * (120 if kind == "snap" else 180) * t) * np.exp(-t * 45) * (1.0 if kind == "snap" else 0.4)
        return 0.45 * (tone + body + low)
    if kind == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        return 0.35 * np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 40)
    if kind == "whoosh":
        n = int(dur * SR)
        return 0.55 * sweep_noise(dur, 250, 2600, rng) * env(n, 0.55, 0.45, 1.6)
    if kind == "shimmer":
        n = int(dur * SR)
        return 0.22 * sweep_noise(dur, 3000, 9000, rng, 0.4) * env(n, 0.3, 0.6, 1.2)
    if kind == "air":
        n = int(dur * SR)
        return 0.7 * sweep_noise(dur, 400, 5000, rng, 0.9) * env(n, 0.92, 0.05, 1.4)
    if kind == "sizzle":
        n = int(dur * SR)
        hiss = bandnoise(n, 3500, 12000, rng)
        crackle = np.convolve((rng.random(n) > 0.9985) * rng.standard_normal(n), np.exp(-np.arange(200) / 25), "same")
        return 0.25 * (hiss * 0.5 + crackle / (np.abs(crackle).max() + 1e-9)) * env(n, 0.3, 0.2, 1.0)
    if kind == "impact":
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        boom = np.sin(2 * np.pi * (52 - 14 * t) * t) * np.exp(-t * 2.6)
        burst = bandnoise(n, 200, 6000, rng) * np.exp(-t * 7)
        return 0.9 * boom + 0.35 * burst
    raise ValueError(kind)


def soundtrack(product, total_s, path):
    rng = np.random.default_rng(7)
    mix = np.zeros(int(total_s * SR) + SR)
    for ev in PRODUCTS[product]["sfx"]:
        kind, t0 = ev[0], ev[1]
        s = sfx(kind, rng, (ev[2] - t0) if len(ev) > 2 else None)
        i = int(t0 * SR)
        mix[i:i + len(s)] += s[:len(mix) - i]
    room = bandnoise(len(mix), 60, 900, rng) * 0.015
    mix = (mix + room)[:int(total_s * SR)]
    mix = np.tanh(mix * 1.2) * 0.8
    st = np.stack([mix, mix], -1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- main

def main(product, rd, out):
    meta = json.load(open(os.path.join(rd, "curves.json")))
    n_total = meta["frame_end"]
    anim_end = meta["anim_end"]
    graph = Graph(os.path.join(rd, "curves.json"), n_total)
    bg = gradient()
    wav = out.replace(".mp4", "_sfx.wav")
    soundtrack(product, n_total / FPS, wav)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS),
           "-i", "-", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:v", "libx264", "-crf", "17",
           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
           "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    blue = np.zeros((PH, W, 3), np.float32) + np.array(CLAY_END_BLUE, np.float32)
    for fr in range(1, n_total + 1):
        canvas = np.zeros((1920, W, 3), np.float32)
        if fr <= anim_end:
            clay = np.asarray(Image.open(os.path.join(rd, "clay", f"{fr:04d}.png")).convert("RGB"), np.float32)
            fin = final_panel(os.path.join(rd, "final", f"{fr:04d}.png"), bg)
            flash = max(0.0, (fr - (anim_end - 6)) / 6.0) ** 2
            fin = fin * (1 - flash) + 250 * flash
            if fr > anim_end - 3:
                k = (fr - (anim_end - 3)) / 3.0
                clay = clay * (1 - k) + blue * k
        else:
            clay = blue
            fin = end_card(product, fr - anim_end - 1)
        canvas[TOP:TOP + PH] = clay
        canvas[TOP + PH:TOP + 2 * PH] = fin
        canvas[TOP + 2 * PH:TOP + 2 * PH + GH] = graph.frame(fr)
        p.stdin.write(np.clip(canvas, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    print(out, n_total, "frames")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
