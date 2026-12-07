#!/usr/bin/env python3
"""Cut the rendered previs frames into the animatic: end card, SFX, a clean 6.8 s MP4 without the end card (the MAGI
reference video) and an 8 s review MP4 with shot labels and timecode burned in.

  python3 -I build_animatic.py FRAMES_DIR SFX.wav OUT_DIR
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FPS, TOTAL = 25, 200
SHOTS = [  # (id, first frame, frames, label, move)
    (1, 0, 20, "PACK ORBIT", "arc 54° + push-in + 7° roll"),
    (2, 20, 14, "CAP LIFT", "macro, slow push; overcap exits up"),
    (3, 34, 8, "PUMP PRESS", "extreme macro; pearl blooms at nozzle"),
    (4, 42, 10, "DRY FROND", "locked; serum pearl falls in"),
    (5, 52, 14, "UNFURL", "fast push-in + arc 30° + roll"),
    (6, 66, 16, "EMULSION MACRO", "drift; gold beads rise diagonally"),
    (7, 82, 12, "HAND SWIPE", "top-down; finger draws a stroke"),
    (8, 94, 10, "CHEEK PRESS", "slow push; fingertips press in"),
    (9, 104, 10, "PACK + SUN + FINGER", "push-in; sun slit sweeps; finger enters"),
    (10, 114, 6, "RIPPLE", "macro; pearl hits water"),
    (11, 120, 50, "HERO LOW ANGLE", "low arc 10° + roll out; face soft behind"),
    (12, 170, 30, "END CARD", "hard cut; logo; chime to silence"),
]
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
THIN = "/usr/share/fonts/opentype/inter/Inter-Light.otf"


def end_card(w, h):
    im = Image.new("RGB", (w, h), (250, 250, 249))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(THIN if os.path.exists(THIN) else FONT, int(w * 0.11))
    f2 = ImageFont.truetype(FONT, int(w * 0.04))
    t1, t2 = "NU SKIN", "Vitamin C Serum"
    for txt, f, y, col in ((t1, f1, 0.46, (0, 128, 150)), (t2, f2, 0.54, (60, 60, 60))):
        bw = d.textlength(txt, font=f)
        d.text(((w - bw) / 2, h * y), txt, font=f, fill=col)
    return im


def main(frames, sfx, out):
    os.makedirs(out, exist_ok=True)
    seq = os.path.join(out, "seq"); os.makedirs(seq, exist_ok=True)
    w, h = Image.open(os.path.join(frames, "f0000.png")).size
    card = end_card(w, h)
    lab = ImageFont.truetype(FONT, int(w * 0.034))
    small = ImageFont.truetype(FONT, int(w * 0.026))
    last = None
    for f in range(TOTAL):
        p = os.path.join(frames, f"f{f:04d}.png")
        if f >= 170:
            im = card.copy()
        elif os.path.exists(p):
            im = Image.open(p).convert("RGB"); last = im
        else:
            im = last.copy()
        im.save(os.path.join(seq, f"c{f:04d}.png"))
        sid, f0, n, name, move = next(s for s in SHOTS if s[1] <= f < s[1] + s[2])
        a = im.copy(); d = ImageDraw.Draw(a, "RGBA")
        d.rectangle((0, h - int(h * 0.105), w, h), fill=(0, 0, 0, 150))
        d.text((w * 0.04, h - h * 0.095), f"S{sid:02d}  {name}", font=lab, fill=(255, 255, 255))
        d.text((w * 0.04, h - h * 0.05), move, font=small, fill=(220, 220, 220))
        tc = f"{f / FPS:4.2f}s  f{f:03d}"
        d.text((w - d.textlength(tc, font=small) - w * 0.04, h - h * 0.095), tc, font=small, fill=(255, 210, 120))
        a.save(os.path.join(seq, f"a{f:04d}.png"))
    enc = ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    # clean = the MAGI reference video: shots 1-11 only (6.8 s), no end card (the logo is composited in post)
    for pre, name, nf in (("c", "animatic_clean.mp4", 170), ("a", "animatic_review.mp4", TOTAL)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(seq, pre + "%04d.png"),
                        "-i", sfx, "-frames:v", str(nf), "-vf", "scale=720:1280:flags=lanczos", *enc, "-c:a", "aac",
                        "-b:a", "192k", "-t", f"{nf / FPS:.2f}", "-movflags", "+faststart", os.path.join(out, name)],
                       check=True)
    print("ok", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
