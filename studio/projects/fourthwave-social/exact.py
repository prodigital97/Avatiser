#!/usr/bin/env python3
"""Fourthwave social hooks, built frame for frame on the two reference reels.

  python3 exact.py TEMPLATE CLIP CLIP_IN STILLS_DIR REF_AUDIO_VIDEO OUT.mp4 --stills a,b,c,d,e,f,g

TEMPLATE is "pickup" (Defdb3eIoWN) or "hold" (DeugeM6JHQJ). Frame counts were measured from the references with ffmpeg
scene detection; both are 30 fps:
  pickup: opener 71 frames (hand reaches and lifts the product), then 7 stills of 18,18,18,22,18,20,18 frames = 203 (6.767 s)
  hold:   opener 60 frames (product already in hand),             then 7 stills of 18,18,18,22,18,20,24 frames = 198 (6.600 s)
As in the references: hard cuts, static stills (no push-in), the hook text on the opener only (white boxes, black
condensed serif, centred about 31% down), no end card, and the reference reel's own audio, unedited, as the only sound.
Output is 1080x1920 at 30 fps.
"""
import argparse, os, subprocess
from PIL import Image, ImageDraw, ImageFont

T = {"pickup": (71, [18, 18, 18, 22, 18, 20, 18]), "hold": (60, [18, 18, 18, 22, 18, 20, 24])}
p = argparse.ArgumentParser()
p.add_argument("template", choices=T); p.add_argument("clip"); p.add_argument("clip_in", type=float)
p.add_argument("stills_dir"); p.add_argument("ref"); p.add_argument("out")
p.add_argument("--stills", required=True, help="7 comma-separated still names (no .jpg) or absolute paths")
p.add_argument("--text", default="Creating fake campaigns|for beauty brands until they|hire me")
p.add_argument("--text-y", type=int, default=596)
p.add_argument("--opener-frames", type=int, help="override the template opener length (e.g. 90 for a 3 s hook)")
p.add_argument("--audio-ss", type=float, default=0.0, help="start offset into REF audio (s)")
a = p.parse_args()
W, H, FPS = 1080, 1920, 30
op, still_frames = T[a.template]
op = a.opener_frames or op
names = a.stills.split(",")
assert len(names) == 7, "the references use exactly 7 stills"
tmp = os.path.splitext(a.out)[0] + "_parts"; os.makedirs(tmp, exist_ok=True)
J = lambda n: os.path.join(tmp, n)
run = lambda args: subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)

# hook text, matched to the references: one white rounded box per line, boxes touching, black condensed serif
f = ImageFont.truetype("/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf", 64)
o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o); lh, padx, pady = 62, 20, 8
lines = a.text.split("|"); imgs = []
for t in lines:
    tw = round(d.textlength(t, font=f)) + 4; ti = Image.new("RGBA", (tw, lh + 20))
    ImageDraw.Draw(ti).text((2, 4), t, font=f, fill=(0, 0, 0, 255)); imgs.append(ti.resize((round(tw * 0.9), ti.height), Image.LANCZOS))
y0 = a.text_y - len(lines) * lh // 2
for i, ti in enumerate(imgs):
    x = (W - ti.width) // 2; y = y0 + i * lh
    d.rounded_rectangle((x - padx, y - pady, x + ti.width + padx, y + lh + pady), 18, fill=(255, 255, 255, 255))
for i, ti in enumerate(imgs): o.alpha_composite(ti, ((W - ti.width) // 2, y0 + i * lh - 2))
o.save(J("text.png"))

# opener: the pickup clip window, text from frame 1
run(["-ss", str(a.clip_in), "-i", a.clip, "-i", J("text.png"), "-filter_complex",
     f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}[v];[v][1:v]overlay=0:0,format=yuv420p",
     "-frames:v", str(op), "-an", "-c:v", "libx264", "-crf", "15", "-preset", "slow", J("s0.mp4")])
segs = [J("s0.mp4")]
for i, (n, fr) in enumerate(zip(names, still_frames), 1):
    src = n if os.path.isabs(n) else os.path.join(a.stills_dir, n if os.path.splitext(n)[1] else n + ".jpg")
    run(["-loop", "1", "-i", src, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p",
         "-frames:v", str(fr), "-c:v", "libx264", "-crf", "15", "-preset", "slow", J(f"s{i}.mp4")])
    segs.append(J(f"s{i}.mp4"))
open(J("list.txt"), "w").write("".join(f"file '{s}'\n" for s in segs))
run(["-f", "concat", "-safe", "0", "-i", J("list.txt"), "-c", "copy", J("video.mp4")])
total = op + sum(still_frames)
run(["-i", J("video.mp4"), "-ss", str(a.audio_ss), "-i", a.ref, "-map", "0:v", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
     "-t", f"{total / FPS:.4f}", "-movflags", "+faststart", a.out])
print(a.out, f"{total} frames, {total / FPS:.3f} s")
