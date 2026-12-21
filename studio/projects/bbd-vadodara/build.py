#!/usr/bin/env python3
"""BBD Vadodara 2027 promo reel: cut to the Pinterest reference's exact frame timing.

Usage: python3 -I build.py WORK_DIR OUT.mp4 [--music music_v2.m4a] [--music-offset 0.05]

WORK_DIR holds:
  clips/m00_phone.mp4 … m16_ikonic.mp4   Muse Video 2 clips (720x1280, 24 fps, 4 s)
  pdf/p-000.jpg                          the flattened event poster (1748x2480)
  logos/ikonic_bbd.png, logos/footer.png poster crops
  audio/<music>                          Seed Audio 1.5 bed

Timing (30 fps, 430 frames = 14.33 s, same as the reference reel):
  opener 80 frames · 16 montage shots (cuts at 80,94,111,…,327) · end card 103 frames.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter

FPS = 30
W, H = 1080, 1920
OPENER = 80
CUTS = [80, 94, 111, 126, 142, 158, 173, 189, 205, 220, 236, 252, 267, 283, 299, 314, 327]
END = 430
# clip label, edit-window start (s) inside the 4 s Muse clip
SHOTS = [("m01_wall", 0.8), ("m02_brushes", 0.6), ("m03_chai", 0.8), ("m04_visitor", 0.5),
         ("m05_gyk", 0.8), ("m06_bluesky", 0.6), ("m07_facial", 0.6), ("m08_makeup", 0.6),
         ("m09_brows", 0.6), ("m10_lash", 0.6), ("m11_cheers", 0.5), ("m12_blowdry", 0.5),
         ("m13_olivia", 0.8), ("m14_handshake", 0.6), ("m15_ballroom", 0.8), ("m16_ikonic", 0.6)]
OPENER_HOLD = 0.5  # freeze the first opener frame so the answer tap lands just before the cut

# poster crop boxes in 1618-wide display coords (x1.08 -> 1748-wide original)
K = 1.08
BOX = {"tag": (385, 585, 1235, 650), "city": (105, 922, 815, 1138), "date": (130, 1148, 855, 1250),
       "venue": (100, 1258, 835, 1368), "brands": (65, 1395, 955, 1485), "free": (60, 1762, 630, 1885),
       "qr": (1140, 1555, 1450, 1875), "contact": (255, 1900, 1365, 1995), "web": (220, 2000, 1400, 2055)}


def run(cmd):
    subprocess.run(cmd, check=True)


def feather(im, r=10):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rectangle((r, r, im.width - r, im.height - r), fill=255)
    return m.filter(ImageFilter.GaussianBlur(r / 2))


def endcard_layers(work):
    P = Image.open(f"{work}/pdf/p-000.jpg").convert("RGB")
    get = lambda n: P.crop(tuple(int(v * K) for v in BOX[n]))
    def fit(im, w): return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    L = []  # (image, x, y)
    def add(im, y, x=None): L.append((im, (W - im.width) // 2 if x is None else x, y))
    add(fit(Image.open(f"{work}/logos/ikonic_bbd.png").convert("RGB"), 560), 95)
    add(fit(get("tag"), 860), 590)
    add(fit(get("city"), 700), 690)
    add(fit(get("date"), 780), 915)
    add(fit(get("venue"), 800), 1040)
    add(fit(get("brands"), 880), 1175)
    add(fit(get("free"), 580), 1340, 40)
    add(fit(get("qr"), 300), 1290, 730)
    add(fit(get("contact"), 1000), 1625)
    add(fit(get("web"), 1000), 1725)
    add(fit(Image.open(f"{work}/logos/footer.png").convert("RGB"), 1060), 1800)
    return L


def background():
    bg = Image.new("RGB", (W, H))
    top, bot = (253, 244, 242), (248, 228, 228)
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
    return bg


def render_endcard(work, out_dir, n):
    bg, layers = background(), endcard_layers(work)
    masks = [feather(im) for im, _, _ in layers]
    for f in range(n):
        fr = bg.copy()
        for i, ((im, x, y), m) in enumerate(zip(layers, masks)):
            t = min(1, max(0, (f - 2 * i) / 8))          # staggered 8-frame rise-in
            if t <= 0: continue
            e = 1 - (1 - t) ** 3
            a = m.point(lambda v: int(v * e))
            fr.paste(im, (x, y + round(24 * (1 - e))), a)
        fade = (f - (n - 11)) / 10                          # fade to black over the last 10 frames
        if fade > 0:
            fr = Image.blend(fr, Image.new("RGB", (W, H)), min(1, fade))
        fr.save(f"{out_dir}/ec_{f:04d}.png")


def main():
    a = sys.argv[1:]
    work, out = a[0], a[1]
    music = a[a.index("--music") + 1] if "--music" in a else "music_v2.m4a"
    moff = float(a[a.index("--music-offset") + 1]) if "--music-offset" in a else 0.05
    tmp = tempfile.mkdtemp()
    vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1"
    segs = []
    # opener: hold first frame, then play; exactly 80 frames
    o = f"{tmp}/s00.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/clips/m00_phone.mp4", "-vf",
         f"tpad=start_duration={OPENER_HOLD}:start_mode=clone,{vf}", "-frames:v", str(OPENER),
         "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", o])
    segs.append(o)
    for i, (lab, ws) in enumerate(SHOTS):
        nfr = CUTS[i + 1] - CUTS[i]
        s = f"{tmp}/s{i + 1:02d}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ws}", "-i", f"{work}/clips/{lab}.mp4", "-vf", vf,
             "-frames:v", str(nfr), "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", s])
        segs.append(s)
    ec = f"{tmp}/ec"; os.makedirs(ec)
    render_endcard(work, ec, END - CUTS[-1])
    s = f"{tmp}/s99.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{ec}/ec_%04d.png",
         "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", s])
    segs.append(s)
    with open(f"{tmp}/list.txt", "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in segs)
    dur = END / FPS
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
         "-i", f"{work}/audio/{music}", "-filter_complex",
         f"[1:a]adelay={int(moff * 1000)}:all=1,apad,atrim=0:{dur},afade=t=out:st={dur - 0.5}:d=0.5,"
         f"loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur}", "-movflags", "+faststart", out])
    print(out)


if __name__ == "__main__":
    main()
