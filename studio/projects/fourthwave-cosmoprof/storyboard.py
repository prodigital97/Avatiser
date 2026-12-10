#!/usr/bin/env python3
"""Fourthwave Studio, Cosmoprof India screen film (60 s, 16:9 TV): storyboard frames built from the real assets.

  python3 -I storyboard.py ASSETS_DIR SCRATCH_DIR OUT_DIR

ASSETS_DIR: the Fourthwave-Assets folder (Images/, Videos/). SCRATCH_DIR: the studio scratch (for the social grids and
the plain packshot card). Writes one 1920x1080 frame per beat (B01.jpg ...) and storyboard.jpg (all beats, labelled).
The layouts here (full, panels, split, grids, end card) are the ones the final cut uses.
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

A, SCR, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
IVORY, INK = (244, 239, 232), (24, 22, 20)
FD = "/usr/share/fonts/opentype/inter/"
f = lambda s, w="SemiBold": ImageFont.truetype(f"{FD}InterDisplay-{w}.otf", s)
img = lambda p: Image.open(os.path.join(A, "Images", p)).convert("RGB")


def vid(name, t):
    p = tempfile.mktemp(suffix=".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(A, "Videos", name), "-frames:v", "1",
                    "-q:v", "2", p], check=True)
    return Image.open(p).convert("RGB")


def fit(im, w, h):  # cover-crop to w x h
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def canvas(bg=IVORY):
    return Image.new("RGB", (W, H), bg)


def panels(ims, gap=24, pad=72, bg=IVORY, top=72):
    """n vertical panels side by side, centred, each 9:16 at the full safe height."""
    c = canvas(bg); h = H - top - pad; w = round(h * 9 / 16)
    tot = len(ims) * w + (len(ims) - 1) * gap; x = (W - tot) // 2
    for im in ims:
        c.paste(fit(im, w, h), (x, top)); x += w + gap
    return c


def blurfill(im):
    """A vertical clip centred on a blurred, darkened copy of itself (for single 9:16 moments)."""
    c = fit(im, W, H).filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.55))
    h = H; w = round(h * 9 / 16); c.paste(fit(im, w, h), ((W - w) // 2, 0)); return c


def supers(c, title, sub=None, dark=False, pos="bl"):
    d = ImageDraw.Draw(c); col = (255, 255, 255) if dark else INK
    x, y = (96, H - 190) if pos == "bl" else (96, 80)
    if not dark:
        tw = max(d.textlength(title, font=f(64)), d.textlength(sub or "", font=f(34, "Regular"))) + 64
        d.rectangle((x - 32, y - 24, x - 32 + tw, y + (120 if sub else 92)), fill=IVORY)
    d.text((x, y), title, font=f(64), fill=col)
    if sub:
        d.text((x, y + 78), sub, font=f(34, "Regular"), fill=col)
    return c


def card(im, label):
    c = Image.new("RGB", (520, 700), (255, 255, 255)); t = im.copy(); t.thumbnail((440, 520))
    c.paste(t, ((520 - t.width) // 2, 60)); d = ImageDraw.Draw(c)
    d.text((40, 610), label, font=f(30, "Medium"), fill=INK); return c


B = []
# B01 cold open: IKONIC straightener film, native 16:9
c = fit(vid("IKONIC_Straightener-film_client-supplied.mp4", 6), W, H)
B.append(("0:00-0:04", "Cold open: IKONIC straightener film, full screen", supers(c, "FOURTHWAVE STUDIO", dark=True)))
# B02 the promise: one photo in, everything out
c = canvas(); pk = card(Image.open(os.path.join(SCR, "fw/src/p_tube.png")).convert("RGB"), "What the brand sends")
c.paste(pk, (110, 190)); d = ImageDraw.Draw(c); d.text((680, 500), "→", font=f(120, "Light"), fill=INK)
h = 936; w = round(h * 9 / 16)
c.paste(fit(vid("Olivia_UGC_client-supplied.mp4", 5), w, h), (860, 72))
c.paste(fit(vid("Olivia_CalmAtNoon-film.mp4", 10.3), w, h), (860 + w + 24, 72))
B.append(("0:04-0:09", "The promise: one packshot → a UGC ad and a concept film (Olivia)",
          supers(c, "One product photo.", "Every asset your launch needs.", pos="tl")))
# B03 product films
c = panels([vid("NOAK_LineThatStays-film.mp4", 10.5), vid("Olivia_CalmAtNoon-film.mp4", 12.0),
            vid("NuSkin_WakesOnContact-v2-film.mp4", 7)])
B.append(("0:09-0:17", "Product & concept films: NOAK · Olivia · Nu Skin, three vertical panels", supers(c, "Product films")))
# B04 model campaigns
c = panels([img("NOAK_Social_M1-hero-pen.jpg"), img("NuSkin_FilmKeys_K7-cheek-press.jpg"),
            img("Skinbell_RealLight_05-S5-apply-profile.jpg")])
B.append(("0:17-0:23", "Model campaigns: slow push on three stills (NOAK · Nu Skin · Skinbell)",
          supers(c, "Model campaigns", "No shoot day. No casting call.")))
# B05 UGC
c = panels([vid("Olivia_UGC_client-supplied.mp4", 8), vid("Hairdryer_UGC_client-supplied.mp4", 6)])
B.append(("0:23-0:29", "UGC ads: Olivia SPF + hair-dryer creator clips, with their own sound", supers(c, "UGC-style ads")))
# B06 texture & macro
c = panels([img("NOAK_LineThatStays_S05-stroke-water.jpg"), img("Olivia_CalmAtNoon_S05-oil-petal.jpg"),
            img("NuSkin_FilmKeys_K5-emulsion-macro.jpg")])
B.append(("0:29-0:34", "Texture & macro: two quick sets of three, changing every ~1.5 s",
          supers(c, "Texture & macro")))
# B07 social packages: three 3x3 grids
c = canvas(); gw = 560; gh = round(gw * 1.25); x = (W - 3 * gw - 2 * 40) // 2
for g in [os.path.join(SCR, "noak/social_pkg/grid-preview.jpg"), os.path.join(SCR, "scoop/out2/grid.jpg"),
          os.path.join(SCR, "sunhours/out/grid.jpg")]:
    c.paste(fit(Image.open(g).convert("RGB"), gw, gh), (x, 60)); x += gw + 40
B.append(("0:34-0:40", "Social packages: three 3×3 feeds, tiles popping in (NOAK · Skinbell × 2)",
          supers(c, "Social packages", "Feed · stories · reels")))
# B08 marketplace
c = canvas(); c.paste(fit(img("SkinMiracle_PureGold_marketplace_aplus-01-header.jpg"), W, 470), (0, 0))
x = 60; s = 344
for p in ["cream", "gel", "kit", "serum", "toner"]:
    c.paste(fit(img(f"SkinMiracle_PureGold_marketplace_pdp-{p}-01-main.jpg"), s, s), (x, 510)); x += s + 26
B.append(("0:40-0:46", "Marketplace: Pure Gold A+ banner, then the PDP set sliding in",
          supers(c, "Marketplace & e-com", "PDP · A+ · web · email")))
# B09 launch film
c = fit(vid("IKONIC_Dryer-launch-film_client-supplied.mp4", 5), W, H)
B.append(("0:46-0:51", "Launch film: IKONIC Dynamite dryer, full screen", supers(c, "Launch films", dark=True)))
# B10 hooks
c = panels([vid("Fourthwave_OnePhoto-1-sunscreen-ugc.mp4", 1.0), vid("Fourthwave_OnePhoto-3-straightener-film.mp4", 3.2),
            vid("Fourthwave_OnePhoto-4-dryer-launch.mp4", 1.6)])
B.append(("0:51-0:55", "Performance hooks: the 'Client: here's one photo' reels", supers(c, "Hooks that stop the scroll")))
# B11 end card
c = canvas(); d = ImageDraw.Draw(c)
d.text((W // 2, 380), "FOURTHWAVE STUDIO", font=f(110, "Bold"), fill=INK, anchor="mm")
d.text((W // 2, 490), "Studio-grade beauty content, without the studio.", font=f(46, "Regular"), fill=INK, anchor="mm")
d.text((W // 2, 590), "Films · Model campaigns · UGC · Social · Marketplace", font=f(36, "Medium"), fill=(110, 100, 90),
       anchor="mm")
d.rectangle((W // 2 - 110, 670, W // 2 + 110, 890), outline=INK, width=4)
d.text((W // 2, 780), "QR", font=f(48, "Medium"), fill=INK, anchor="mm")
d.text((W // 2, 950), "Booth [  ]  ·  fourthwave.studio  ·  +91 [  ]", font=f(34, "Regular"), fill=INK, anchor="mm")
B.append(("0:55-1:00", "End card: logo, line, services, QR, booth — then loop", c))

for i, (_, _, im) in enumerate(B, 1):
    im.save(os.path.join(OUT, f"B{i:02d}.jpg"), quality=90)
tw, th, gap, lab = 620, 349, 28, 92
cols = 3; rows = (len(B) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * (th + lab) + (rows + 1) * gap + 90), (255, 255, 255))
d = ImageDraw.Draw(sheet)
d.text((gap, 26), "Fourthwave Studio × Cosmoprof India · 60 s · 16:9 screen film · storyboard", font=f(40), fill=INK)
for i, (tc, desc, im) in enumerate(B):
    r, k = divmod(i, cols); x = gap + k * (tw + gap); y = 90 + gap + r * (th + lab + gap)
    sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
    d.text((x, y + th + 8), f"B{i + 1:02d}  {tc}", font=f(26), fill=INK)
    d.text((x, y + th + 44), desc[:62], font=f(21, "Regular"), fill=(90, 85, 80))
sheet.save(os.path.join(OUT, "storyboard.jpg"), quality=90)
print("ok", len(B), "beats")
