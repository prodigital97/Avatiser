#!/usr/bin/env python3
"""ReSpark × BBD Vadodara 2027 exhibitor announcement (7.7 s, 1080x1920, 30 fps).

Usage: python3 -I build.py WORK_DIR BBD_LOGO.png OUT.mp4 [--stall "Stall No. 12"]

WORK_DIR holds clips/rv0_stall.mp4, clips/rv1_tablet.mp4 (Muse Video 2), dl/Respark_new_logo.png
(transparent logo from respark.in) and audio/music_v1.wav (Seed Audio 1.5).

Cuts sit on the music's hits: 0–32 hook (spark impact at 1.07 s) · 32–80 stall · 80–114 tablet ·
114–231 end card (big hit at 3.79 s).
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H = 30, 1080, 1920
HOOK, STALL, TAB, END = 32, 80, 114, 231
RED, CHAR, INK = (236, 37, 39), (58, 58, 60), (18, 18, 18)
FD = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(f"{FD}Inter-{w}.otf", s)
def ease(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def run(c): subprocess.run(c, check=True)


def text_c(d, y, s, f, fill, x=None):
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2 if x is None else x, y), s, font=f, fill=fill)


def hook_frames(out, logo):
    # a red spark (the logo's rising arrow) shoots up across the frame, then "EXHIBITOR / ANNOUNCEMENT" snaps in
    big, med = font("ExtraBold", 100), font("SemiBold", 44)
    x0, y0, x1, y1 = -80, 1700, 1160, 300          # diagonal path, off-screen to off-screen
    def pt(t): return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    for f in range(HOOK):
        im = Image.new("RGB", (W, H), INK)
        head = ease(f / 11); tail = ease((f - 4) / 11)
        if tail < 1:
            glow = Image.new("RGB", (W, H)); g = ImageDraw.Draw(glow)
            g.line([pt(tail), pt(head)], fill=RED, width=40)
            glow = glow.filter(ImageFilter.GaussianBlur(30))
            im = Image.composite(Image.new("RGB", (W, H), RED), im, glow.convert("L").point(lambda v: min(255, v * 2)))
            d = ImageDraw.Draw(im)
            d.line([pt(tail), pt(head)], fill=(255, 120, 110), width=10)
            hx, hy = pt(head); d.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill="white")
        if f >= 12:
            a = ease((f - 12) / 5)
            lay = Image.new("RGBA", (W, H)); ld = ImageDraw.Draw(lay)
            dy = round(30 * (1 - a))
            text_c(ld, 820 + dy, "EXHIBITOR", big, (255, 255, 255, int(255 * a)))
            text_c(ld, 935 + dy, "ANNOUNCEMENT", big, (255, 255, 255, int(255 * a)))
            bw = 640 * a
            ld.rectangle(((W - bw) / 2, 1100, (W + bw) / 2, 1108), fill=RED + (255,))
            text_c(ld, 1135 + dy, "BBD VADODARA 2027", med, RED + (int(255 * a),))
            im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
        if f >= HOOK - 2:  # white impact flash into the cut
            im = Image.blend(im, Image.new("RGB", (W, H), "white"), 0.5 if f == HOOK - 2 else 0.85)
        im.save(f"{out}/{f:04d}.png")


def caption_png(path, lines, start, n, style):
    """PNG sequence of animated captions for an overlay (RGBA)."""
    os.makedirs(path, exist_ok=True)
    for f in range(n):
        lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
        if style == "stall":
            a = ease((f - start) / 6)
            if a > 0:
                f1, f2 = font("SemiBold", 50), font("ExtraBold", 74)
                y = 1530 + round(28 * (1 - a))
                w = max(d.textlength(lines[0], font=f1), d.textlength(lines[1], font=f2)) + 80
                d.rounded_rectangle(((W - w) / 2, y - 30, (W + w) / 2, y + 170), 26, fill=(18, 18, 18, int(200 * a)))
                text_c(d, y, lines[0], f1, (255, 255, 255, int(255 * a)))
                text_c(d, y + 66, lines[1], f2, RED + (int(255 * a),))
        else:  # three feature words pop one after another
            fb = font("ExtraBold", 70)
            for i, word in enumerate(lines):
                a = ease((f - start - i * 9) / 4)
                if a <= 0: continue
                y = 1340 + i * 120
                w = d.textlength(word, font=fb) + 70
                d.rounded_rectangle(((W - w) / 2, y - 14, (W + w) / 2, y + 96), 18, fill=RED + (int(235 * a),))
                text_c(d, y, word, fb, (255, 255, 255, int(255 * a)))
        lay.save(f"{path}/{f:04d}.png")


def end_frames(out, logo, bbd, stall):
    n = END - TAB
    lg = logo.resize((860, round(logo.height * 860 / logo.width)))
    bb = bbd.resize((520, round(bbd.height * 520 / bbd.width)))
    fm, fb, fs, fx = font("Medium", 44), font("ExtraBold", 58), font("SemiBold", 40), font("Bold", 46)
    for f in range(n):
        im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
        def show(k): return ease((f - k) / 7)
        a = show(0)
        if a > 0:
            al = lg.getchannel("A").point(lambda v: int(v * a))
            im.paste(lg.convert("RGB"), ((W - lg.width) // 2, 250 + round(30 * (1 - a))), al)
        a = show(5)
        if a > 0: text_c(d, 560, "is exhibiting at", fm, tuple(round(255 - (255 - c) * a) for c in CHAR))
        a = show(9)
        if a > 0:
            y = 650 + round(30 * (1 - a))
            panel = Image.new("RGB", (900, 560), (253, 244, 239))
            m = Image.new("L", panel.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 899, 559), 40, fill=int(255 * a))
            im.paste(panel, ((W - 900) // 2, y), m)
            mb = Image.new("L", bb.size, 0); ImageDraw.Draw(mb).rectangle((6, 6, bb.width - 6, bb.height - 6), fill=int(255 * a))
            im.paste(bb, ((W - bb.width) // 2, y + 40), mb.filter(ImageFilter.GaussianBlur(3)))
            d = ImageDraw.Draw(im)
            col = tuple(round(253 - (253 - c) * a) for c in INK)
            text_c(d, y + 300, "6 & 7 JANUARY 2027", fb, col)
            text_c(d, y + 375, "10:00 AM – 6:00 PM", fs, col)
            text_c(d, y + 440, "Regenta Inn by Royal Orchid Hotels,", fs, col)
            text_c(d, y + 490, "Sayajiganj, Vadodara", fs, col)
        a = show(16)
        if a > 0:
            y = 1330 + round(30 * (1 - a))
            s = stall or "VISIT THE RESPARK STALL"
            w = d.textlength(s, font=fx) + 110
            d.rounded_rectangle(((W - w) / 2, y, (W + w) / 2, y + 100), 50, fill=tuple(round(255 - (255 - c) * a) for c in RED))
            text_c(d, y + 22, s, fx, (255, 255, 255))
            text_c(d, y + 140, "See ReSpark live at BBD", fm, tuple(round(255 - (255 - c) * a) for c in CHAR))
        a = show(22)
        if a > 0:
            text_c(d, 1700, "respark.in", font("Bold", 50), tuple(round(255 - (255 - c) * a) for c in RED))
        fade = (f - (n - 9)) / 8
        if fade > 0: im = Image.blend(im, Image.new("RGB", (W, H), "white"), min(1, fade))
        im.save(f"{out}/{f:04d}.png")


def main():
    a = sys.argv[1:]
    work, bbd_path, out = a[0], a[1], a[2]
    stall = a[a.index("--stall") + 1].upper() if "--stall" in a else None
    tmp = tempfile.mkdtemp()
    logo = Image.open(f"{work}/dl/Respark_new_logo.png").convert("RGBA")
    bbd = Image.open(bbd_path).convert("RGB")
    enc = ["-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p"]
    vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1"
    for name, fn in (("hook", lambda p: hook_frames(p, logo)), ("end", lambda p: end_frames(p, logo, bbd, stall))):
        os.makedirs(f"{tmp}/{name}"); fn(f"{tmp}/{name}")
        run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/{name}/%04d.png", *enc, f"{tmp}/{name}.mp4"])
    caption_png(f"{tmp}/cap1", ["ReSpark is exhibiting at", "BBD VADODARA 2027"], 6, STALL - HOOK, "stall")
    caption_png(f"{tmp}/cap2", ["BILLING", "APPOINTMENTS", "WHATSAPP"], 2, TAB - STALL, "words")
    for clip, ss, n, cap, nm in (("rv0_stall", 0.5, STALL - HOOK, "cap1", "s1"), ("rv1_tablet", 0.6, TAB - STALL, "cap2", "s2")):
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", f"{work}/clips/{clip}.mp4", "-framerate", str(FPS),
             "-i", f"{tmp}/{cap}/%04d.png", "-filter_complex", f"[0:v]{vf}[v];[v][1:v]overlay=0:0",
             "-frames:v", str(n), "-an", *enc, f"{tmp}/{nm}.mp4"])
    with open(f"{tmp}/list.txt", "w") as fh:
        for p in ("hook", "s1", "s2", "end"): fh.write(f"file '{tmp}/{p}.mp4'\n")
    dur = END / FPS
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-i", f"{work}/audio/music_v1.wav",
         "-filter_complex", f"[1:a]apad,atrim=0:{dur},afade=t=out:st={dur - 0.4}:d=0.4,loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-t", f"{dur}", "-movflags", "+faststart", out])
    print(out)


if __name__ == "__main__":
    main()
