#!/usr/bin/env python3
"""Fourthwave Studio, Cosmoprof India screen film (60 s, 16:9 TV): storyboard frames built from the real assets,
in the Fourthwave identity (near-black ground, off-white sans + silver serif italic, spaced serif caps, silver logo).

  python3 -I storyboard.py ASSETS_DIR SCRATCH_DIR BRAND_DIR OUT_DIR

ASSETS_DIR: Fourthwave-Assets (Images/, Videos/). SCRATCH_DIR: the studio scratch (social grids, packshot card).
BRAND_DIR: logo-stacked.webp and logo-horizontal.webp (silver on black). Writes B01.jpg ... and storyboard.jpg.
These layouts (full, panels with a lower brand bar, split, grids, end card) are the ones the final cut uses.
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

A, SCR, BR, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
BG, WHITE, SILVER, GREY = (14, 15, 10), (236, 237, 232), (147, 151, 156), (105, 105, 103)
BAR = 176                      # lower brand bar: service label + title on the left, logo on the right
SANS = lambda s, w="SemiBold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf", s)
SERIF = lambda s, it=False: ImageFont.truetype(
    f"/usr/share/fonts/truetype/crosextra/Caladea-{'Italic' if it else 'Regular'}.ttf", s)
img = lambda p: Image.open(os.path.join(A, "Images", p)).convert("RGB")


def logo(name, width):
    """Silver-on-black logo -> RGBA with alpha from brightness, so it sits cleanly on any dark ground."""
    im = Image.open(os.path.join(BR, name)).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    a = im.convert("L").point(lambda v: max(0, min(255, int((v - 24) * 1.25))))
    im.putalpha(a); return im


LOGO_H = logo("logo-horizontal.webp", 300)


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


def spaced(d, xy, text, font, fill, track=0.32, anchor="l"):
    """Letter-spaced caps, like STUDIO in the logo."""
    size = font.size; widths = [d.textlength(ch, font=font) + size * track for ch in text]
    tot = sum(widths) - size * track; x, y = xy
    if anchor == "m": x -= tot / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill); x += w


def brand_bar(c, label, word, accent, full_bleed=False):
    """Lower bar: spaced service label, then 'word' in off-white sans + 'accent' in silver serif italic; logo right."""
    if full_bleed:  # darken the bottom of a full-screen frame so the bar reads
        g = Image.linear_gradient("L").resize((W, 420)).point(lambda v: int(v * 0.85))
        c.paste(Image.new("RGB", (W, 420), BG), (0, H - 420), g)
    else:
        ImageDraw.Draw(c).rectangle((0, H - BAR, W, H), fill=BG)
    d = ImageDraw.Draw(c); y = H - BAR + 22
    spaced(d, (96, y - 4), label, SERIF(28), SILVER)
    d.text((96, y + 40), word, font=SANS(66), fill=WHITE)
    if accent:
        x = 96 + d.textlength(word + " ", font=SANS(66))
        d.text((x, y + 34), accent, font=SERIF(74, True), fill=SILVER)
    d.line((96, H - BAR, 96 + 64, H - BAR), fill=SILVER, width=2) if not full_bleed else None
    c.paste(LOGO_H, (W - 96 - LOGO_H.width, H - BAR // 2 - LOGO_H.height // 2), LOGO_H)
    return c


def canvas():
    return Image.new("RGB", (W, H), BG)


def panels(ims, gap=24, top=56):
    """n vertical 9:16 panels side by side above the brand bar, centred on the dark ground."""
    c = canvas(); h = H - BAR - top - 24; w = round(h * 9 / 16)
    tot = len(ims) * w + (len(ims) - 1) * gap; x = (W - tot) // 2
    for im in ims:
        c.paste(fit(im, w, h), (x, top)); x += w + gap
    return c


B = []
# B01 cold open: IKONIC straightener film, native 16:9
c = fit(vid("IKONIC_Straightener-film_client-supplied.mp4", 6), W, H)
B.append(("0:00-0:04", "Cold open: IKONIC straightener film, full screen", brand_bar(c, "BEAUTY · CONTENT · STUDIO",
          "", None, full_bleed=True)))
# B02 the promise
c = canvas(); d = ImageDraw.Draw(c)
spaced(d, (110, 92), "WHAT THE BRAND SENDS", SERIF(24), GREY)
card = Image.new("RGB", (470, 600), (255, 255, 255)); t = Image.open(os.path.join(SCR, "fw/src/p_tube.png")).convert("RGB")
t.thumbnail((400, 520)); card.paste(t, ((470 - t.width) // 2, 40)); c.paste(card, (110, 140))
d.text((660, 380), "→", font=SANS(110, "Light"), fill=SILVER)
spaced(d, (850, 92), "WHAT WE MAKE FROM IT", SERIF(24), GREY)
h = H - BAR - 140 - 24; w = round(h * 9 / 16)
c.paste(fit(vid("Olivia_UGC_client-supplied.mp4", 5), w, h), (850, 140))
c.paste(fit(vid("Olivia_CalmAtNoon-film.mp4", 10.3), w, h), (850 + w + 24, 140))
B.append(("0:04-0:09", "One packshot → a UGC ad and a concept film (Olivia)",
          brand_bar(c, "ONE PHOTO IN", "Every asset", "out.")))
# B03 product films (set 1 shown; set 2: Skinbell cinematic · Skinbell liquid sun · Nu Skin reel)
c = panels([vid("NOAK_LineThatStays-film.mp4", 10.5), vid("Olivia_CalmAtNoon-film.mp4", 12.0),
            vid("NuSkin_WakesOnContact-v2-film.mp4", 7)])
B.append(("0:09-0:17", "Product films, two sets of three (set 2: Skinbell ×2, Nu Skin)",
          brand_bar(c, "SERVICE 01", "Product", "films")))
# B04 model campaigns, two sets
c = panels([img("Skinbell_EveryTwoHours_01-hero.jpg"), img("SkinMiracle_PureGold_model-campaign_campaign-01-hero-morning-gold.jpg"),
            img("NuSkin_FilmKeys_K8b-hero-low-v2.jpg")])
B.append(("0:17-0:21", "Model campaigns, set 1: Skinbell · Pure Gold · Nu Skin (slow push)",
          brand_bar(c, "SERVICE 02", "Model", "campaigns")))
c = panels([img("Skinbell_SummerScoop_02-C2-wink.jpg"), img("NOAK_LineThatStays_S10-mist-portrait.jpg"),
            img("Skinbell_EveryTwoHours_05-walk.jpg")])
B.append(("0:21-0:25", "Model campaigns, set 2: Skinbell · NOAK · Skinbell",
          brand_bar(c, "NO SHOOT DAY · NO CASTING CALL", "Model", "campaigns")))
# B05 UGC
c = panels([vid("Olivia_UGC_client-supplied.mp4", 8), vid("Hairdryer_UGC_client-supplied.mp4", 6)])
B.append(("0:25-0:31", "UGC ads: Olivia SPF + hair-dryer creator clips, their own sound",
          brand_bar(c, "SERVICE 03", "UGC-style", "ads")))
# B06 texture & macro (set 1 shown; set 2: Skinbell beads · NOAK wing · Olivia cream)
c = panels([img("NOAK_LineThatStays_S05-stroke-water.jpg"), img("Olivia_CalmAtNoon_S05-oil-petal.jpg"),
            img("NuSkin_FilmKeys_K5-emulsion-macro.jpg")])
B.append(("0:31-0:36", "Texture & macro, two quick sets of three",
          brand_bar(c, "SERVICE 04", "Texture", "& macro")))
# B07 social packages
c = canvas(); gw = 548; gh = round(gw * 1.25); gh = min(gh, H - BAR - 80); gw = round(gh / 1.25)
x = (W - 3 * gw - 2 * 40) // 2
for g in [os.path.join(SCR, "noak/social_pkg/grid-preview.jpg"), os.path.join(SCR, "scoop/out2/grid.jpg"),
          os.path.join(SCR, "sunhours/out/grid.jpg")]:
    c.paste(fit(Image.open(g).convert("RGB"), gw, gh), (x, 48)); x += gw + 40
B.append(("0:36-0:42", "Social packages: three 3×3 feeds, tiles popping in",
          brand_bar(c, "SERVICE 05 · FEED · STORIES · REELS", "Social", "packages")))
# B08 marketplace: full A+ banner, PDP mains below
c = canvas(); ban = img("SkinMiracle_PureGold_marketplace_aplus-01-header.jpg")
# banner + 2 columns of PDP tiles must fit W - 192: bw + 32 + 2s + 20 = 1728, s = (bh - 40) / 3, bw = r * bh
r = ban.width / ban.height; bh = int((W - 192 - 52 + 80 / 3) / (r + 2 / 3)); bw = round(r * bh)
y0 = (H - BAR - bh) // 2; c.paste(ban.resize((bw, bh), Image.LANCZOS), (96, y0))
s = (bh - 2 * 20) // 3; x0 = 96 + bw + 32  # PDP mains: 2 columns x 3 rows beside the banner
for i, p in enumerate(["cream", "gel", "kit", "serum", "toner"]):
    c.paste(fit(img(f"SkinMiracle_PureGold_marketplace_pdp-{p}-01-main.jpg"), s, s), (x0 + (i % 2) * (s + 20), y0 + (i // 2) * (s + 20)))
B.append(("0:42-0:48", "Marketplace: Pure Gold A+ banner, then the PDP set sliding in",
          brand_bar(c, "SERVICE 06 · PDP · A+ · WEB · EMAIL", "Marketplace", "& e-com")))
# B09 launch film
c = fit(vid("IKONIC_Dryer-launch-film_client-supplied.mp4", 5), W, H)
B.append(("0:48-0:54", "Launch film: IKONIC Dynamite dryer, full screen",
          brand_bar(c, "SERVICE 07", "Launch", "films", full_bleed=True)))
# B10 end card: logo + brand line left; call-to-action, WhatsApp QR and number right
PHONE, WA = "+91 84510 77267", "918451077267"
WA_TEXT = "Cosmoprof"  # kept to one word: a short URL keeps the QR coarse enough to scan from across the booth


def wa_qr(px):
    """WhatsApp click-to-chat QR, made locally: near-black modules on an off-white tile (plain contrast scans best)."""
    import qrcode, urllib.parse
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=1)
    q.add_data(f"https://wa.me/{WA}?text=" + urllib.parse.quote(WA_TEXT)); q.make(fit=True)
    m = q.make_image(fill_color=BG, back_color=WHITE).convert("RGB")
    k = px // m.width; return m.resize((m.width * k, m.width * k), Image.NEAREST)


c = canvas(); d = ImageDraw.Draw(c); L = logo("logo-stacked.webp", 560)
c.paste(L, (480 - L.width // 2, 200), L)
t1, t2 = "Studio-grade beauty content,", "without the studio."
d.text((480, 680), t1, font=SANS(38, "Light"), fill=WHITE, anchor="mm")
d.text((480, 736), t2, font=SERIF(46, True), fill=SILVER, anchor="mm")
d.line((960, 190, 960, 890), fill=(60, 62, 58), width=2)
X = 1060
spaced(d, (X, 190), "REACH OUT TO KNOW MORE", SERIF(28), SILVER)
d.text((X, 236), "Get this", font=SANS(104), fill=WHITE)
d.text((X, 350), "for your brand.", font=SERIF(112, True), fill=SILVER)
Q = wa_qr(370); c.paste(Q, (X, 530))
qx = X + Q.width + 44
spaced(d, (qx, 590), "CALL OR WHATSAPP", SERIF(26), SILVER)
d.text((qx, 634), PHONE, font=SANS(48), fill=WHITE)
d.text((qx, 712), "Scan to chat on WhatsApp", font=SANS(30, "Light"), fill=SILVER)
B.append(("0:54-1:00", "End card: logo, line, 'Get this for your brand', WhatsApp QR and number, then loop", c))

for i, (_, _, im) in enumerate(B, 1):
    im.save(os.path.join(OUT, f"B{i:02d}.jpg"), quality=90)
# Storyboard sheet, same identity
tw, th, gap, lab = 620, 349, 28, 96
cols = 3; rows = (len(B) + cols - 1) // cols; top = 190
sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, top + rows * (th + lab + gap) + gap), BG)
d = ImageDraw.Draw(sheet); L = logo("logo-horizontal.webp", 420); sheet.paste(L, (gap, 40), L)
d.text((gap + 470, 58), "Cosmoprof India", font=SANS(46), fill=WHITE)
d.text((gap + 470 + d.textlength("Cosmoprof India ", font=SANS(46)), 50), "screen film", font=SERIF(54, True), fill=SILVER)
spaced(d, (gap + 470, 122), "60 SECONDS · 16:9 TV · LOOPING · STORYBOARD", SERIF(22), GREY)
for i, (tc, desc, im) in enumerate(B):
    r, k = divmod(i, cols); x = gap + k * (tw + gap); y = top + r * (th + lab + gap)
    sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
    d.text((x, y + th + 10), f"B{i + 1:02d}", font=SANS(26), fill=SILVER)
    d.text((x + 58, y + th + 10), tc, font=SANS(26, "Regular"), fill=WHITE)
    d.text((x, y + th + 48), desc[:64], font=SANS(21, "Regular"), fill=SILVER)
sheet.save(os.path.join(OUT, "storyboard.jpg"), quality=90)
print("ok", len(B), "frames")
