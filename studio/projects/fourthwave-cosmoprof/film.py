#!/usr/bin/env python3
"""Fourthwave Studio, Cosmoprof India: render the 60 s 16:9 screen film (1920x1080, 25 fps) from the assets.

  python3 -I film.py ASSETS_DIR SCRATCH_DIR BRAND_DIR MUSIC.wav OUT_DIR

Each beat is rendered as its own segment with ffmpeg (panels, pushes, staggered fades), then a PIL overlay (lower
brand bar with the Fourthwave logo, labels, titles) is laid on top. The segments are joined and the music and the one
sync voice (the Olivia UGC in B05, with the music ducked under it) are mixed in.
Audio is normalised to -16 LUFS / -1.5 dBTP. Writes Fourthwave-Cosmoprof-60s.mp4, Fourthwave-Cosmoprof-60s-silent.mp4 and the segments in OUT_DIR/seg.
"""
import os, subprocess, sys, urllib.parse
from PIL import Image, ImageDraw, ImageFont

A, SCR, BR, MUSIC, OUT = sys.argv[1:6]
SEG = os.path.join(OUT, "seg"); os.makedirs(SEG, exist_ok=True)
W, H, FPS = 1920, 1080, 25
BG, WHITE, SILVER, GREY = (14, 15, 10), (236, 237, 232), (147, 151, 156), (105, 105, 103)
BGHEX = "0x0E0F0A"
BAR, LOGO_W = 176, 460
SANS = lambda s, w="SemiBold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf", s)
SERIF = lambda s, it=False: ImageFont.truetype(
    f"/usr/share/fonts/truetype/crosextra/Caladea-{'Italic' if it else 'Regular'}.ttf", s)
V = lambda n: os.path.join(A, "Videos", n + ".mp4")
I = lambda n: os.path.join(A, "Images", n + ".jpg")
PH = H - BAR - 56 - 24; PW = round(PH * 9 / 16)  # 9:16 panel above the bar


def logo(name, width):
    im = Image.open(os.path.join(BR, name)).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.putalpha(im.convert("L").point(lambda v: max(0, min(255, int((v - 24) * 1.25))))); return im


def spaced(d, xy, text, font, fill, track=0.32, anchor="l"):
    widths = [d.textlength(ch, font=font) + font.size * track for ch in text]
    x, y = xy
    if anchor == "m": x -= (sum(widths) - font.size * track) / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill); x += w


def bar_overlay(label, word, accent, full_bleed=False, extra=None):
    """Transparent 1920x1080 overlay: the lower brand bar (or a bottom gradient on full-bleed beats), label, title, logo."""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if full_bleed:
        g = Image.linear_gradient("L").resize((W, 420)).point(lambda v: int(v * 0.85))
        o.paste(Image.new("RGBA", (W, 420), BG + (255,)), (0, H - 420), g)
    else:
        ImageDraw.Draw(o).rectangle((0, H - BAR, W, H), fill=BG + (255,))
    d = ImageDraw.Draw(o); y = H - BAR + 22
    spaced(d, (96, y - 4), label, SERIF(28), SILVER)
    if word:
        d.text((96, y + 40), word, font=SANS(66), fill=WHITE)
        if accent:
            d.text((96 + d.textlength(word + " ", font=SANS(66)), y + 34), accent, font=SERIF(74, True), fill=SILVER)
    if not full_bleed:
        d.line((96, H - BAR, 160, H - BAR), fill=SILVER, width=2)
    L = logo("logo-horizontal.webp", LOGO_W); o.alpha_composite(L, (W - 80 - L.width, H - BAR // 2 - L.height // 2))
    if extra: extra(o, d)
    return o


def run(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def segment(name, dur, sources, layout, overlay):
    """sources: list of (kind, path, t_in); layout: list of (x, y, w, h, push, delay) per source.
    kind 'v' = video from t_in, 'i' = still (slow push if push>0). Each source fades in after its delay."""
    ov = os.path.join(SEG, name + "_ov.png"); overlay.save(ov)
    args = ["-f", "lavfi", "-i", f"color=c={BGHEX}:s={W}x{H}:r={FPS}:d={dur}"]
    for kind, path, t in sources:
        args += (["-ss", str(t), "-t", str(dur + 0.5), "-i", path] if kind == "v"
                 else ["-loop", "1", "-framerate", str(FPS), "-t", str(dur + 0.5), "-i", path])
    args += ["-loop", "1", "-framerate", str(FPS), "-t", str(dur), "-i", ov]
    fc, last = [], "0:v"
    for k, ((kind, _, _), (x, y, w, h, push, delay)) in enumerate(zip(sources, layout), 1):
        if kind == "i" and push:
            n = int(dur * FPS)
            chain = (f"[{k}:v]scale={2 * w}:{2 * h}:force_original_aspect_ratio=increase:flags=lanczos,crop={2 * w}:{2 * h},"
                     f"zoompan=z='1+{push}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={FPS}")
        else:
            chain = (f"[{k}:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}")
        chain += f",setsar=1,format=rgba,fade=t=in:st={delay}:d=0.3:alpha=1[p{k}]"
        fc.append(chain)
        fc.append(f"[{last}][p{k}]overlay={x}:{y}:shortest=0:eof_action=pass[o{k}]"); last = f"o{k}"
    n_ov = len(sources) + 1
    fc.append(f"[{last}][{n_ov}:v]overlay=0:0,trim=duration={dur},setpts=PTS-STARTPTS,format=yuv420p[v]")
    run(args + ["-filter_complex", ";".join(fc), "-map", "[v]", "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "16",
                "-preset", "medium", "-pix_fmt", "yuv420p", os.path.join(SEG, name + ".mp4")])
    return name


def panels(n, gap=24, top=56, push=0.0, stagger=0.12):
    x = (W - (n * PW + (n - 1) * gap)) // 2
    return [(x + i * (PW + gap), top, PW, PH, push, i * stagger) for i in range(n)]


FULL = [(0, 0, W, H, 0, 0)]
segs = []
# B01 cold open
segs.append(segment("s01", 4.0, [("v", V("IKONIC_Straightener-film_client-supplied"), 3.6)], FULL,
                    bar_overlay("BEAUTY · CONTENT · STUDIO", "", None, full_bleed=True)))


# B02 the promise: packshot card -> UGC + film
def b02_extra(o, d):
    spaced(d, (110, 92), "WHAT THE BRAND SENDS", SERIF(26), SILVER)
    card = Image.new("RGBA", (470, 600), (255, 255, 255, 255)); t = Image.open(os.path.join(SCR, "fw/src/p_tube.png")).convert("RGB")
    t.thumbnail((400, 520)); card.paste(t, ((470 - t.width) // 2, 40)); o.alpha_composite(card, (110, 140))
    d.text((660, 380), "→", font=SANS(110, "Light"), fill=SILVER)
    spaced(d, (850, 92), "WHAT WE MAKE FROM IT", SERIF(26), SILVER)


h2 = H - BAR - 140 - 24; w2 = round(h2 * 9 / 16)
segs.append(segment("s02", 5.0, [("v", V("Olivia_UGC_client-supplied"), 0.0), ("v", V("Olivia_CalmAtNoon-film"), 9.6)],
                    [(850, 140, w2, h2, 0, 0.5), (850 + w2 + 24, 140, w2, h2, 0, 1.0)],
                    bar_overlay("ONE PHOTO IN", "Every asset", "out.", extra=b02_extra)))
# B03 product films, two sets
segs.append(segment("s03", 4.0, [("v", V("NOAK_LineThatStays-film"), 8.6), ("v", V("Olivia_CalmAtNoon-film"), 3.3),
                                 ("v", V("NuSkin_WakesOnContact-v2-film"), 3.5)], panels(3),
                    bar_overlay("SERVICE 01", "Product", "films")))
segs.append(segment("s04", 4.0, [("v", V("Skinbell_cinematic"), 7.0), ("v", V("Skinbell_liquid-sun"), 2.5),
                                 ("v", V("NuSkin_VitaminC-reel"), 6.0)], panels(3, stagger=0),
                    bar_overlay("SERVICE 01", "Product", "films")))
# B04 model campaigns, two sets of stills with a slow push
segs.append(segment("s05", 4.0, [("i", I("Skinbell_EveryTwoHours_01-hero"), 0),
                                 ("i", I("SkinMiracle_PureGold_model-campaign_campaign-01-hero-morning-gold"), 0),
                                 ("i", I("NuSkin_FilmKeys_K8b-hero-low-v2"), 0)], panels(3, push=0.05),
                    bar_overlay("SERVICE 02", "Model", "campaigns")))
segs.append(segment("s06", 4.0, [("i", I("Skinbell_SummerScoop_02-C2-wink"), 0), ("i", I("NOAK_LineThatStays_S10-mist-portrait"), 0),
                                 ("i", I("Skinbell_EveryTwoHours_05-walk"), 0)], panels(3, push=0.05),
                    bar_overlay("NO SHOOT DAY · NO CASTING CALL", "Model", "campaigns")))
# B05 UGC (Olivia's voice is mixed in later)
segs.append(segment("s07", 6.0, [("v", V("Olivia_UGC_client-supplied"), 6.0), ("v", V("Hairdryer_UGC_client-supplied"), 6.0)],
                    panels(2), bar_overlay("SERVICE 03", "UGC-style", "ads")))
# B06 texture & macro, two quick sets
segs.append(segment("s08", 2.5, [("i", I("NOAK_LineThatStays_S05-stroke-water"), 0), ("i", I("Olivia_CalmAtNoon_S05-oil-petal"), 0),
                                 ("i", I("NuSkin_FilmKeys_K5-emulsion-macro"), 0)], panels(3, push=0.06, stagger=0.08),
                    bar_overlay("SERVICE 04", "Texture", "& macro")))
segs.append(segment("s09", 2.5, [("i", I("Skinbell_SunRitual_A5-beads_still"), 0), ("i", I("NOAK_LineThatStays_S11-eye-macro"), 0),
                                 ("i", I("Olivia_CalmAtNoon_S06-cream-knife"), 0)], panels(3, push=0.06, stagger=0),
                    bar_overlay("SERVICE 04", "Texture", "& macro")))
# B07 social packages: three 3x3 grids, staggered
gw = (W - 192 - 2 * 48) // 3; gh = round(gw * 1.25); gx = (W - 3 * gw - 2 * 48) // 2; gy = (H - BAR - gh) // 2
grids = [os.path.join(SCR, "noak/social_pkg/grid-preview.jpg"), os.path.join(SCR, "scoop/out2/grid.jpg"),
         os.path.join(SCR, "sunhours/out/grid.jpg")]
segs.append(segment("s10", 6.0, [("i", g, 0) for g in grids],
                    [(gx + i * (gw + 48), gy, gw, gh, 0.03, i * 0.35) for i in range(3)],
                    bar_overlay("SERVICE 05 · FEED · STORIES · REELS", "Social", "packages")))
# B08 marketplace: A+ banner left, PDP mains popping in beside it
ban = Image.open(I("SkinMiracle_PureGold_marketplace_aplus-01-header")); r = ban.width / ban.height
bh = int((W - 192 - 52 + 80 / 3) / (r + 2 / 3)); bw = round(r * bh); y0 = (H - BAR - bh) // 2; s = (bh - 40) // 3
srcs = [("i", I("SkinMiracle_PureGold_marketplace_aplus-01-header"), 0)]
lay = [(96, y0, bw, bh, 0.03, 0)]
for i, p in enumerate(["cream", "gel", "kit", "serum", "toner"]):
    srcs.append(("i", I(f"SkinMiracle_PureGold_marketplace_pdp-{p}-01-main"), 0))
    lay.append((96 + bw + 32 + (i % 2) * (s + 20), y0 + (i // 2) * (s + 20), s, s, 0, 0.8 + i * 0.25))
segs.append(segment("s11", 6.0, srcs, lay, bar_overlay("SERVICE 06 · PDP · A+ · WEB · EMAIL", "Marketplace", "& e-com")))
# B09 launch film
segs.append(segment("s12", 6.0, [("v", V("IKONIC_Dryer-launch-film_client-supplied"), 1.2)], FULL,
                    bar_overlay("SERVICE 07", "Launch", "films", full_bleed=True)))


# B10 end card: static (the QR must hold still to scan), fades in, holds, fades to black for the loop
def end_card():
    import qrcode
    c = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(c); L = logo("logo-stacked.webp", 560)
    c.paste(L, (480 - L.width // 2, 200), L)
    d.text((480, 680), "Studio-grade beauty content,", font=SANS(38, "Light"), fill=WHITE, anchor="mm")
    d.text((480, 736), "without the studio.", font=SERIF(46, True), fill=SILVER, anchor="mm")
    d.line((960, 190, 960, 890), fill=(60, 62, 58), width=2); X = 1060
    spaced(d, (X, 190), "REACH OUT TO KNOW MORE", SERIF(28), SILVER)
    d.text((X, 236), "Get this", font=SANS(104), fill=WHITE)
    d.text((X, 350), "for your brand.", font=SERIF(112, True), fill=SILVER)
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=1)
    q.add_data("https://wa.me/918451077267?text=" + urllib.parse.quote("Cosmoprof")); q.make(fit=True)
    m = q.make_image(fill_color=BG, back_color=WHITE).convert("RGB"); k = 370 // m.width
    Q = m.resize((m.width * k, m.width * k), Image.NEAREST); c.paste(Q, (X, 530)); qx = X + Q.width + 44
    spaced(d, (qx, 590), "CALL OR WHATSAPP", SERIF(26), SILVER)
    d.text((qx, 634), "+91 84510 77267", font=SANS(48), fill=WHITE)
    d.text((qx, 712), "Scan to chat on WhatsApp", font=SANS(30, "Light"), fill=SILVER)
    return c


ec = os.path.join(SEG, "s13_card.png"); end_card().save(ec)
run(["-loop", "1", "-framerate", str(FPS), "-t", "6", "-i", ec, "-vf",
     f"fade=t=in:st=0:d=0.4:color={BGHEX},fade=t=out:st=5.3:d=0.7:color=black,format=yuv420p", "-r", str(FPS),
     "-c:v", "libx264", "-crf", "16", "-preset", "medium", os.path.join(SEG, "s13.mp4")])
segs.append("s13")

# Join, then mix: music bed, ducked to 30% under the Olivia UGC voice in B05 (25.0-31.0 s)
lst = os.path.join(SEG, "list.txt")
open(lst, "w").write("".join(f"file '{os.path.join(SEG, s + '.mp4')}'\n" for s in segs))
silent = os.path.join(OUT, "Fourthwave-Cosmoprof-60s-silent.mp4")
run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", silent])
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", silent],
                           capture_output=True, text=True).stdout)
fc = ("[1:a]atrim=0:{d},volume='if(between(t,25,31),0.3,1)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={fo}:d=1.2[m];"
      "[2:a]atrim=6:12,asetpts=PTS-STARTPTS,afade=t=in:d=0.2,afade=t=out:st=5.6:d=0.4,adelay=25000|25000,volume=1.6[u];"
      "[m][u]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]").format(d=dur, fo=dur - 1.2)
run(["-i", silent, "-i", MUSIC, "-i", V("Olivia_UGC_client-supplied"), "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
     os.path.join(OUT, "Fourthwave-Cosmoprof-60s.mp4")])
print(f"ok {dur:.2f}s ->", OUT)
