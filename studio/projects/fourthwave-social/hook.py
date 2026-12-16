#!/usr/bin/env python3
"""Fourthwave social hook #1: "Found it in-store. Gave it a campaign." (NOAK Sketch Eyeliner test).

  python3 hook.py CLIP STILLS_DIR BRAND_DIR SFX_DIR MUSIC OUT_DIR [--in 0.3 --out 2.7]

Structure (from the hook reels studied in fw/an: a ~2 s handheld store pickup under a caption, then campaign stills
cut on a ~0.55 s pulse): opener = the MAGI-2 pickup clip window, montage = 6 approved NOAK campaign stills at 0.55 s
each with a slow push-in, end card = Fourthwave logo and contact. 1080x1920, 30 fps, -14 LUFS.
"""
import argparse, os, subprocess
from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser()
for k in ("clip", "stills", "brand", "sfx", "music", "out"): p.add_argument(k)
p.add_argument("--in", dest="t_in", type=float, default=0.3)
p.add_argument("--out", dest="t_out", type=float, default=2.7)
p.add_argument("--speed", type=float, default=1.0, help="opener speed factor (>1 = faster)")
p.add_argument("--pulse", type=float, default=0.55, help="seconds per still; set to the music's beat period")
p.add_argument("--music-db", type=float, default=-15, help="bed level; ~-1 for a full-mix track such as the Fourthwave hook bed")
p.add_argument("--fx-db", type=float, default=0, help="offset added to every effect level")
p.add_argument("--stills-list", default="02-S01a-hero,03-S03-tip-macro,05-S07-tilt-float,09-S08-draw,10-S11-eye-macro,11-S10-mist-portrait",
               help="comma-separated still names (without .jpg) in STILLS_DIR")
p.add_argument("--hook-text", default="", help="Instagram-style opener text, lines split by '|' (replaces the Fourthwave pill caption)")
p.add_argument("--hook-y", type=int, default=470, help="vertical centre of the hook text, px")
p.add_argument("--no-montage-text", action="store_true", help="no caption over the campaign stills")
p.add_argument("--end-dur", type=float, default=1.8, help="end card length, s (set to whole beats to land the fade on the beat)")
p.add_argument("--name", default="Fourthwave-Hook01-InStore-NOAK.mp4")
a = p.parse_args()
os.makedirs(a.out, exist_ok=True)
W, H, FPS, PULSE = 1080, 1920, 30, a.pulse
BG, WHITE, SILVER = (14, 15, 10), (236, 237, 232), (147, 151, 156)
SANS = lambda s, w="SemiBold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf", s)
SERIF = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf", s)
STILLS = a.stills_list.split(",")
O = lambda n: os.path.abspath(os.path.join(a.out, n))


def run(args): subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)


def caption(name, plain, accent, y):
    """Transparent overlay: a dark Fourthwave pill with white sans text and a silver serif-italic accent word."""
    o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o); f1, f2 = SANS(64), SERIF(76)
    w1 = d.textlength(plain + " ", font=f1); w = w1 + d.textlength(accent, font=f2); x = (W - w) / 2
    d.rounded_rectangle((x - 44, y - 30, x + w + 44, y + 92), 26, fill=BG + (225,))
    d.text((x, y), plain, font=f1, fill=WHITE); d.text((x + w1, y - 8), accent, font=f2, fill=SILVER)
    o.save(O(name)); return O(name)


def ig_caption(name, lines, cy=470, size=62, squeeze=0.9):
    """Instagram 'classic' look: black condensed serif on white rounded boxes, one box per line, boxes touching."""
    f = ImageFont.truetype("/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf", size)
    o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o); lh = round(size * 1.12); padx, pady = 22, 8
    imgs = []
    for t in lines:
        tw = round(d.textlength(t, font=f)) + 4; ti = Image.new("RGBA", (tw, lh + 20)); ImageDraw.Draw(ti).text((2, 4), t, font=f, fill=(0, 0, 0, 255))
        imgs.append(ti.resize((round(tw * squeeze), ti.height), Image.LANCZOS))
    y0 = cy - len(lines) * lh // 2
    for i, ti in enumerate(imgs):  # boxes first so the text sits on top of the overlaps
        x = (W - ti.width) // 2; y = y0 + i * lh
        d.rounded_rectangle((x - padx, y - pady, x + ti.width + padx, y + lh + pady), 18, fill=(255, 255, 255, 255))
    for i, ti in enumerate(imgs):
        o.alpha_composite(ti, ((W - ti.width) // 2, y0 + i * lh - 2))
    o.save(O(name)); return O(name)


# 1. opener: the pickup clip window under the hook caption
cap1 = ig_caption("cap1.png", a.hook_text.split("|"), cy=a.hook_y) if a.hook_text else caption("cap1.png", "Found it", "in-store.", 330)
dur1 = (a.t_out - a.t_in) / a.speed
F = lambda t: round(t * FPS)  # every cut is placed on the frame nearest its beat time, so errors never accumulate
run(["-ss", str(a.t_in), "-i", a.clip, "-loop", "1", "-i", cap1, "-filter_complex",
     f"[0:v]setpts=PTS/{a.speed},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}[v];"
     f"[1:v]fade=t=in:st=0:d=0.12:alpha=1[c];[v][c]overlay=0:0:shortest=1,format=yuv420p",
     "-frames:v", str(F(dur1)), "-an", "-c:v", "libx264", "-crf", "16", "-preset", "slow", O("s1.mp4")])

# 2. montage: approved campaign stills on the beat ("name" = 1 beat, "name:2" = 2 beats), slow push-in
cap2 = O("blank.png") if a.no_montage_text else caption("cap2.png", "Gave it a", "campaign.", 330)
if a.no_montage_text: Image.new("RGBA", (W, H)).save(cap2)
def still_path(n):
    if os.path.isabs(n): return n
    return os.path.join(a.stills, n if os.path.splitext(n)[1] else n + ".jpg")
items = [(n.rsplit(":", 1)[0], float(n.rsplit(":", 1)[1])) if ":" in n else (n, 1.0) for n in STILLS]
cuts = [dur1]
for _, b in items: cuts.append(cuts[-1] + b * PULSE)
segs = []
for i, (n, b) in enumerate(items):
    fr = F(cuts[i + 1]) - F(cuts[i])
    run(["-loop", "1", "-i", still_path(n), "-i", cap2, "-filter_complex",
         f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},setsar=1,zoompan=z='1+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s={W}x{H}:fps={FPS}[v];"
         f"[v][1:v]overlay=0:0,format=yuv420p", "-frames:v", str(fr), "-c:v", "libx264", "-crf", "16", "-preset", "slow",
         O(f"m{i}.mp4")])
    segs.append(O(f"m{i}.mp4"))

# 3. end card
c = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(c)
L = Image.open(os.path.join(a.brand, "logo-stacked.webp")).convert("RGB"); L = L.resize((620, round(L.height * 620 / L.width)))
c.paste(L, ((W - L.width) // 2, 560))
d.text((W / 2, 1140), "Studio-grade beauty content,", font=SANS(46, "Light"), fill=WHITE, anchor="mm")
d.text((W / 2, 1210), "without the studio.", font=SERIF(58), fill=SILVER, anchor="mm")
d.text((W / 2, 1420), "Get this for your brand", font=SANS(44), fill=WHITE, anchor="mm")
d.text((W / 2, 1490), "WhatsApp +91 84510 77267", font=SANS(40, "Light"), fill=SILVER, anchor="mm")
c.save(O("end.png")); END = a.end_dur
T = cuts[-1] + END
run(["-loop", "1", "-i", O("end.png"), "-vf", f"fps={FPS},fade=t=in:st=0:d=0.2:color=0x0E0F0A,format=yuv420p",
     "-frames:v", str(F(T) - F(cuts[-1])), "-c:v", "libx264", "-crf", "16", O("s3.mp4")])

lst = O("list.txt")
open(lst, "w").write("".join(f"file '{s}'\n" for s in [O("s1.mp4")] + segs + [O("s3.mp4")]))
run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", O("video.mp4")])

# audio: music bed + effects on the cuts (lift whoosh, shutter on each still, logo sting)
t_m = dur1
fx = [("whoosh2", t_m - 0.12, -4), ("hit", t_m, -6), ("logo", cuts[-1] + 0.05, -3)]
fx += [("shutter", t, -9) for t in cuts[1:-1]]
fx += [("cap", max(0.0, 0.55 / a.speed), -10)]  # the product clicking free of the stand
ins = ["-i", a.music] + sum((["-i", os.path.join(a.sfx, f"{n}.wav")] for n, _, _ in fx), [])
fg = [f"[0:a]atrim=0:{T},volume={a.music_db}dB,afade=t=in:d=0.05,afade=t=out:st={T-0.6}:d=0.6[bed]"]
for i, (n, t, db) in enumerate(fx, 1):
    fg.append(f"[{i}:a]volume={db + a.fx_db}dB,adelay={int(t*1000)}|{int(t*1000)}[f{i}]")
fg.append("[bed]" + "".join(f"[f{i}]" for i in range(1, len(fx) + 1)) +
          f"amix=inputs={len(fx)+1}:normalize=0,atrim=0:{T},loudnorm=I=-12.8:TP=-1.0:LRA=9,alimiter=limit=0.85:level=false[aout]")
run(ins + ["-filter_complex", ";".join(fg), "-map", "[aout]", "-ar", "48000", "-c:a", "pcm_s16le", O("mix.wav")])
run(["-i", O("video.mp4"), "-i", O("mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
     "-shortest", "-movflags", "+faststart", O(a.name)])
print(O(a.name), f"{T:.2f}s", "cuts:", " ".join(f"{t:.3f}" for t in cuts))
