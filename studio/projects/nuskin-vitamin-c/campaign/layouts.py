#!/usr/bin/env python3
"""Lay out the "Wakes on Contact" image campaign: feed, story, web and e-com formats plus a review board.

  python3 -I layouts.py STILLS_DIR OUT_DIR
STILLS_DIR holds the approved stills by label (C1-ingredient-hero.png, K8b-hero-low-v2.png, ...), not in git.
Type is set in Inter as a placeholder; the product's own label carries the brand mark. Swap in the official logo
lock-up and brand fonts before release. Claims stay to the product page (stabilised vitamin C, Resurrection Plant,
morning and night after cleansing and toning); no brightening, fairness or before/after language.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
INK, SUB, PAPER, TEAL = (28, 36, 38), (92, 104, 106), (249, 248, 245), (18, 139, 150)


def font(w, size):
    return ImageFont.truetype(FD + {"light": "Inter-Light.otf", "reg": "Inter-Regular.otf",
                                    "med": "Inter-Medium.otf"}[w], size)


def cover(im, w, h, fy=0.5, fx=0.5):
    """Scale to cover w x h, then crop; fy/fx pick where the crop sits (0 top/left, 1 bottom/right)."""
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = round((im.width - w) * fx), round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def band(name, still, size, img_h, head, sub, foot, fy=0.5):
    """Editorial layout: the photograph above, a paper band with the line below, so type never sits on skin or label."""
    W, H = size
    im = Image.new("RGB", size, PAPER)
    im.paste(cover(Image.open(f"{SRC}/{still}.png").convert("RGB"), W, img_h, fy), (0, 0))
    d = ImageDraw.Draw(im)
    m = round(W * 0.07)
    y = img_h + round(W * 0.045)
    d.text((m, y), head, font=font("light", round(W * 0.064)), fill=INK)
    y += round(W * 0.088)
    d.text((m, y), sub, font=font("reg", round(W * 0.027)), fill=SUB)
    d.text((m, H - round(W * 0.05)), foot, font=font("med", round(W * 0.022)), fill=TEAL, anchor="ls")
    im.save(f"{OUT}/{name}.jpg", quality=94)
    return name


def banner(name, still, size, head, sub, foot):
    """Web banner: the frame was shot with clean wall on the right half for copy."""
    W, H = size
    im = cover(Image.open(f"{SRC}/{still}.png").convert("RGB"), W, H)
    d = ImageDraw.Draw(im)
    x, y = round(W * 0.53), round(H * 0.36)
    d.text((x, y), head, font=font("light", round(H * 0.08)), fill=INK)
    d.text((x, y + round(H * 0.14)), sub, font=font("reg", round(H * 0.03)), fill=SUB)
    d.text((x, y + round(H * 0.25)), foot, font=font("med", round(H * 0.026)), fill=TEAL)
    im.save(f"{OUT}/{name}.jpg", quality=94)
    return name


def plain(name, still, size, fy=0.5):
    cover(Image.open(f"{SRC}/{still}.png").convert("RGB"), *size, fy).save(f"{OUT}/{name}.jpg", quality=94)
    return name


PRODUCT = "Nu Skin Vitamin C Serum  ·  15 ml"
made = [
    band("01-feed-kv", "C2-model-kv", (1080, 1350), 1060, "Wakes on contact.",
         "Stabilised vitamin C for a fresh, dewy look.", PRODUCT, fy=0.35),
    band("02-feed-ingredient", "C1-ingredient-hero", (1080, 1350), 1060, "Born to revive.",
         "With glyceryl glucoside from the Resurrection Plant.", PRODUCT, fy=0.6),
    band("03-feed-texture", "C3-texture-swatch", (1080, 1350), 1060, "Light. Milky. Easy.",
         "A lightweight serum that sinks in with a soft sheen.", PRODUCT, fy=0.6),
    band("04-story-hero", "K8b-hero-low-v2", (1080, 1920), 1600, "Wakes on contact.",
         "Morning and night, after cleansing and toning.", PRODUCT, fy=0.3),
    band("05-story-ritual", "K7-cheek-press", (1080, 1920), 1600, "Press. Breathe. Wake.",
         "Press onto cheeks and forehead, avoiding the eyes.", PRODUCT, fy=0.4),
    band("06-story-awakening", "K4-unfurled-rosette", (1080, 1920), 1600, "Dormant to dewy.",
         "Inspired by the plant that revives with water.", PRODUCT),
    banner("07-web-banner", "C6-web-banner", (1920, 1080), "Wakes on contact.",
           "Nu Skin Vitamin C Serum with stabilised vitamin C,\nvegan collagen and Resurrection Plant extract.",
           "Morning and night  ·  15 ml"),
    plain("08-ecom-hero", "C4-ecom-square", (2000, 2000)),
    plain("09-ecom-flatlay", "C5-flatlay", (2000, 2000)),
    plain("10-ecom-texture", "K5-emulsion-macro", (2000, 2000)),
]

# Review board: every layout on one sheet, in campaign order.
ims = [Image.open(f"{OUT}/{n}.jpg") for n in made]
rows = [ims[0:3] + ims[3:6], [ims[6]] + ims[7:10]]
H = 640
rows = [[i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in r] for r in rows]
g = 24
Wb = max(sum(i.width for i in r) + g * (len(r) + 1) for r in rows)
top = 150
board = Image.new("RGB", (Wb, top + len(rows) * (H + g) + g), PAPER)
d = ImageDraw.Draw(board)
d.text((g, 40), "Nu Skin Vitamin C Serum  —  Wakes on Contact  ·  image campaign", font=font("light", 54), fill=INK)
d.text((g, 108), "Feed 4:5  ·  Stories 9:16  ·  Web 16:9  ·  E-com 1:1        placeholder type; official logo and fonts to drop in",
       font=font("reg", 24), fill=SUB)
y = top
for r in rows:
    x = g
    for i in r:
        board.paste(i, (x, y)); x += i.width + g
    y += H + g
board.save(f"{OUT}/00-campaign-board.jpg", quality=90)
print("\n".join(["00-campaign-board", *made]))
