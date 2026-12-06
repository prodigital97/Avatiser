#!/usr/bin/env python3
"""Writes jobs_package.json: the source images for the full Avatiser service package (Pure Gold line).

Run: python3 studio/projects/gold-suspended/jobs_package.py
Then: python3 studio/tools/kie_run.py studio/projects/gold-suspended/jobs_package.json \
      studio/projects/gold-suspended/renders/package --ledger studio/projects/gold-suspended/ledger.csv
"""
import json, os

SER = "https://cdn.shopify.com/s/files/1/0670/7619/4585/files/71.png?v=1753179799"   # real serum photo on white, FRONT (72.png is the back)
KIT = "https://cdn.shopify.com/s/files/1/0670/7619/4585/files/6.png?v=1753789352"    # real photo of all four packs
CS = "https://tempfile.aiquickdraw.com/seedream55/1796552766509-4cfixq4nq1l.png"     # approved character sheet (R1)
HERO = "https://tempfile.aiquickdraw.com/seedream55/1796553426301-lgvs0x68k.png"     # hero-v3 (Morning Gold)

FACE = ("a North Indian woman in her early thirties, unmistakably South Asian, light wheatish skin with a warm golden "
        "undertone, an oval face with high cheekbones and a softly tapered jaw, large almond-shaped dark-brown eyes, "
        "thick softly arched black brows, a straight nose with a tiny gold stud in the left nostril, full lips with a "
        "defined cupid's bow, a small mole just above the right corner of her mouth, thick black hair")
SKIN = ("skin unretouched and dewy, with visible pores and fine vellus hair, never oily, plastic or airbrushed")
PAL = ("Palette: the packs' satin yellow gold and suspended gold leaf, clear gel, warm ivory and white; nothing else "
       "saturated.")
SERUM = ("the Pure Gold Serum exactly as in the real photo: a slim cylindrical airless bottle, satin yellow-gold metal "
         "cap with two thin white ring lines, a narrow polished gold collar, a clear window of clear gel full of "
         "suspended gold leaf with the Skin Miracle logo and PURE GOLD SERUM printed in dark ink, a satin gold base with "
         "two thin white ring lines")
SER_SCALE = ("STRICT PRODUCT SCALE LOCK: the serum bottle is about 11 cm tall and 3.5 cm across; it never grows or "
             "shrinks.")
WHITE = ("on a pure seamless white background (#FFFFFF) with only a soft, natural contact shadow directly beneath; "
         "crisp medium-format studio light, a large soft key from front-left and a thin vertical highlight running "
         "down the metal, neutral colour, tack sharp. Only this one product in frame: no box, no props, no other "
         "products, no reflections of a studio. No added text, logos or watermarks other than the product's own label.")
END = "No text, captions, stickers, logos or watermarks other than the product's own label."


def bottle50(name_lines, which, leaf):
    return (
        f"Professional e-commerce packshot, square. Image 1 is a real studio photo of the Pure Gold Serum 30ml; image 2 "
        f"is a real photo of the whole Pure Gold range, where the bottle on the {which} is the {name_lines[0]} 50ml. "
        f"Photograph that 50ml bottle alone, upright, front label square to camera, centred, filling about 85% of the "
        f"frame height, with the same lens, light and finish as image 1. The bottle exactly as in image 2: a slim "
        f"cylindrical airless bottle about 14.5 cm tall and 3.6 cm across, taller than the serum, a tall satin "
        f"yellow-gold metal cap with two thin white ring lines, a clear window of clear gel with {leaf}, a satin gold "
        f"base with two thin white ring lines; cap and base plain metal, no embossing. Printed in dark ink straight on "
        f"the clear window, copied from image 2: at the top the black lightning-bolt S mark of short horizontal lines "
        f"in a bracket with the handwritten script wordmark SkinMiracle beside it, three small stars above and a "
        f"swoosh underline, FRANCE in small spaced capitals beneath; in the middle {name_lines[1]} in bold geometric "
        f"sans-serif capitals; near the bottom 50ml. Fine back-label print shows faintly through the gel. "
        f"Photographed {WHITE}")


jobs = []


def job(label, prompt, refs, ar, credits=None):
    jobs.append({"label": label, "credits": credits or round(6.3 + 1.44 * len(refs), 2), "body": {
        "model": "seedream/5-5-image-to-image",
        "input": {"prompt": prompt, "image_urls": refs, "aspect_ratio": ar, "size": "2K", "output_format": "png"}}})


# --- A. Marketplace packshots -------------------------------------------------------------------------------
jobs.append({"label": "kit-up2x", "credits": 3, "body": {"model": "kie/image-upscale",
             "input": {"image_url": KIT, "upscale_factor": "2"}}})
jobs.append({"label": "serum-cut", "credits": 1, "body": {"model": "recraft/remove-background",
             "input": {"image": SER}}})

job("pk-gel", bottle50(["Pure Gold Cleansing Gel", "PURE GOLD over CLEANSING over GEL (three lines)"],
                       "far left", "sparse, scattered gold leaf flakes"), [SER, KIT], "1:1")
job("pk-toner", bottle50(["Pure Gold Toner", "PURE GOLD over TONER (two lines)"],
                         "far right", "dense suspended gold leaf flakes"), [SER, KIT], "1:1")
job("pk-cream",
    "Professional e-commerce packshot, square. Image 1 is a real photo of the whole Pure Gold range; the small jar at "
    "the front left is the Pure Gold Day Cream 20g. Photograph that jar alone, closed, centred, front label square to "
    "camera, camera a few degrees above so the top of the lid just shows, filling about 80% of the frame width. The "
    "jar exactly as in image 1: a squat frosted-glass jar about 5.5 cm across and 3.5 cm tall, a smooth polished "
    "yellow-gold screw lid with no embossing, and a satin pale taupe label band around the glass printed in dark "
    "ink, copied from image 1: at the left the black lightning-bolt S mark with the handwritten script wordmark "
    "SkinMiracle and FRANCE beneath; at the right PURE GOLD over DAY CREAM in geometric sans-serif capitals with a "
    "small two-line descriptor under it. Photographed " + WHITE, [KIT], "1:1")

# --- A3 / A2. Macro, scale and texture ---------------------------------------------------------------------
job("mac-serum",
    "Macro texture photograph, square, 100mm macro lens at f/4. Image 1 is the real Pure Gold Serum. A single "
    "domed bead of the serum, crystal-clear gel holding three or four flakes of suspended gold leaf, about 1.5 cm "
    "across, rests on a slab of clear glass laid on honed ivory travertine. Low warm morning sun rakes in from the "
    "left, so the gold flakes glint and the bead throws a small golden caustic onto the stone. Behind it, softly out "
    "of focus, stands " + SERUM + ", upright, label to camera. " + SER_SCALE + " Only the bead and this one bottle; "
    "nothing else. " + PAL + " Crisp medium-format digital, clean neutral grade; a faint fingerprint smudge on the "
    "glass edge, a hairline vein in the stone. " + END, [SER], "1:1")
job("mac-cream",
    "Macro texture photograph, square, 100mm macro lens, camera about 45 degrees above. Image 1 shows the real "
    "Pure Gold Day Cream jar (small frosted-glass jar, front left). That jar, open, sits on honed ivory travertine, "
    "its satin pale taupe label band facing camera exactly as in image 1; its smooth polished gold lid rests upside "
    "down beside it. Inside, a smooth ivory cream with one soft swirled peak and a single shallow fingertip swipe "
    "showing its rich, cushiony texture. Low warm sun rakes across the cream from the left so every ridge of the "
    "swirl holds a highlight and a soft shadow. STRICT PRODUCT SCALE LOCK: the jar is about 5.5 cm across and 3.5 cm "
    "tall, the lid the same diameter; they never grow or shrink. Only this jar and its lid; nothing else. " + PAL +
    " Crisp medium-format digital, clean neutral grade; a tiny smudge of cream on the jar's rim. " + END, [KIT], "1:1")
job("scale-hand",
    "Face-free product photograph, square, 85mm lens. Image 1 is the approved model's character sheet (take only her "
    "skin tone and hands); image 2 is the real Pure Gold Serum. A woman's hand, light wheatish skin with a warm golden "
    "undertone exactly as in image 1, natural short nails with clear polish, knuckle creases kept, holds " + SERUM +
    " upright between thumb and four fingers around the gold base, the label fully uncovered and square to camera. "
    "The cuff of an ivory cotton-satin robe at the wrist. Background: a warm ivory limewash wall with a soft diagonal "
    "shadow of window light. STRICT PRODUCT SCALE LOCK: the serum bottle is about 11 cm tall and 3.5 cm across, "
    "slightly taller than her hand is wide, the cap rising above her index finger; it never grows or shrinks. "
    "No face in frame. Only this one bottle. " + PAL + " Crisp medium-format digital, clean neutral grade; " + SKIN +
    ". " + END, [CS, SER], "1:1")

# --- B. UGC (phone-shot look) ------------------------------------------------------------------------------
UGC_LOOK = ("Smartphone photo look: 26mm wide phone lens, slight noise, auto white balance a touch warm, everyday "
            "real-home light, not cinematic, not studio.")
job("ugc-selfie",
    "Front-camera selfie, vertical, shot at arm's length by the woman herself. The woman is exactly the woman in "
    "image 1: " + FACE + " in a loose messy bun with strands free. Keep her face, bone structure, eyes, brows, nose "
    "stud and mole exactly. She wears an oversized white cotton t-shirt, sitting on a bed with crumpled white "
    "sheets, soft morning daylight from a window beside her, a plain beige wall behind. She holds " + SERUM + " (image "
    "2) up beside her cheek with her other hand, label facing the lens and uncovered, and gives a relaxed, genuine "
    "closed-lip smile, eyes to the lens, eyebrows lifted slightly. Bare skin with a fresh morning dewiness; " + SKIN +
    ". STRICT PRODUCT SCALE LOCK: the serum bottle is about 11 cm tall and 3.5 cm across, about two-thirds of her "
    "face height; it never grows or shrinks. Only this one bottle. " + UGC_LOOK + " " + END, [CS, SER], "9:16")
job("ugc-apply",
    "Front-camera selfie video still, vertical, close: face and one hand. The woman is exactly the woman in image 1: "
    + FACE + " pulled back in a claw clip. Keep her face, bone structure, eyes, brows, nose stud and mole exactly. "
    "Freshly cleansed face, a white towel turban slipping off one side. With the pads of two fingertips she pats a "
    "small amount of clear gel serum, a few tiny gold flecks caught in it, onto her cheekbone well below the eye; "
    "eyes half-closed, a small pleased smile. Bathroom setting: white tiles, warm bathroom vanity light from above "
    "the mirror, a slightly fogged edge. No product bottle in frame. " + SKIN + "; a few droplets of water at the "
    "hairline. " + UGC_LOOK + " No text, captions, stickers, logos or watermarks.", [CS], "9:16")
job("ugc-shelf",
    "Casual phone photo, vertical 4:5, looking down at a bathroom vanity shelf, as if the owner snapped her routine. "
    "Image 1 is the real Pure Gold range. On a white marble vanity top, the four products from image 1 stand in a "
    "loose row, labels to camera, exactly as photographed: the Cleansing Gel 50ml, the Toner 50ml and the Serum 30ml "
    "(slim gold-capped airless bottles with clear windows of gel and suspended gold leaf) and the small frosted-glass "
    "Day Cream jar with its gold lid. A woman's hand, light wheatish skin with a warm golden undertone, natural nails, "
    "reaches in from the right and lifts the serum by its gold base. Around them, everyday life: a folded white face "
    "towel, a small ceramic tray with a gold hair clip, a sprig of eucalyptus in a glass. STRICT PRODUCT SCALE LOCK: "
    "the 50ml bottles are about 14.5 cm tall, the serum about 11 cm, the jar about 5.5 cm across and 3.5 cm tall; "
    "they never grow or shrink. Only these four products. Window daylight from the left. " + UGC_LOOK + " " + END,
    [KIT], "3:4")

# --- A8. Seasonal re-skin: wedding-season gifting -------------------------------------------------------------
job("gift",
    "Luxury still-life photograph, vertical 4:5, 90mm lens, camera slightly above. Image 1 is the real Golden Glow "
    "Ritual kit: an ivory linen-textured gift box with a gold foil frame and the Skin Miracle logo, and the four Pure "
    "Gold products. Wedding-season gifting: the ivory box stands open on draped raw ivory silk, a wide gold satin "
    "ribbon loosened around it, and the four products stand in front of it exactly as in image 1, labels to camera: "
    "the Cleansing Gel 50ml, the Day Cream jar, the Serum 30ml and the Toner 50ml. Around them, a few strands of "
    "fresh white jasmine buds, three or four loose marigold petals, a small brass diya out of focus at the back with "
    "a soft flame. Warm late-evening tungsten light from the left, a gentle glow through the gel so the gold leaf "
    "shines. STRICT PRODUCT SCALE LOCK: the 50ml bottles are about 14.5 cm tall, the serum about 11 cm, the jar "
    "about 5.5 cm across; the box about 30 cm wide; they never grow or shrink. Only these products and this box. "
    + PAL + " Crisp medium-format digital, clean warm grade. " + END, [KIT], "3:4")

# --- G / C. Web banner and vertical hero -------------------------------------------------------------------
job("web-banner",
    "Wide website hero banner, 16:9, editorial beauty photograph, 85mm lens. Image 1 is the approved campaign hero; "
    "image 2 the approved model's character sheet; image 3 the real Pure Gold Serum. Same woman, same set, same light "
    "and colour as image 1: " + FACE + " in a low loose centre-parted bun, an ivory cotton-satin robe open at the "
    "collarbones, small gold stud earrings. Do not change her face. Compose her in the right third of the frame, "
    "head and shoulders, chin lifted toward the light, eyes softly closed, holding " + SERUM + " upright at chin "
    "height in her left hand, label to camera. The left 55% of the frame is calm empty space: the warm ivory "
    "limewash wall with the soft shadow of sunlight and a faint haze of steam, kept clean for headline copy. "
    "Low early-morning sun from behind camera right, a soft white bounce from front-left. " + SER_SCALE + " Only this "
    "one bottle. " + PAL + " Crisp medium-format digital, clean neutral grade; " + SKIN + ". " + END,
    [HERO, CS, SER], "16:9")
job("hero-916",
    "Recompose image 1 as a vertical 9:16 frame for stories. Keep the photograph exactly: the same woman, face, "
    "skin texture, robe, hands, grip, the serum bottle and its label, the set, sunlight and colour grade. Extend the "
    "frame upward with more of the warm ivory limewash wall and steam above her head, and downward to her waist "
    "with the robe and the travertine ledge, so her face sits in the upper third. Do not change her face or the "
    "bottle. " + SER_SCALE + " " + END, [HERO], "9:16")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs_package.json")
json.dump(jobs, open(out, "w"), indent=1)
print(out, len(jobs), "jobs, about", round(sum(j["credits"] for j in jobs), 2), "credits")
