#!/usr/bin/env python3
"""Seedream 5.5 jobs that complete the "Wakes on Contact" image campaign (feed, e-com and web formats).

  python3 -I make_stills.py REF_DIR OUT_JOBS.json
REF_DIR: pack.png, A1.png, S4b.png (approved end-frame face), K1b.png, K3.png, K4.png, K6.png (not in git).
"""
import json, sys

R, OUT = sys.argv[1], sys.argv[2]
LOOK = ("Hard warm morning sunlight through a narrow slit from the left, crisp shadows, clean white set, neutral grade "
        "with teal and soft gold accents. Crisp medium-format digital, premium skincare campaign photograph, fine natural "
        "grain, no smoothing. No text, logos or watermarks other than the product's own label.")
PACK = ("the Nu Skin Vitamin C Serum bottle exactly as in the product photo: small teal-blue airless pump bottle, frosted "
        "translucent overcap, white pump, label sharp, unchanged and square to camera. STRICT PRODUCT SCALE LOCK: the "
        "bottle is about 9 cm tall and 2.8 cm wide; it never grows or shrinks. Only this one bottle in frame. ")
SERUM = "The serum is a milky-white lightweight lotion with a soft satin sheen. "
FACE = ("FACE LOCK: exactly the woman in the model photos, identical face: round soft face, full dark arched brows, "
        "almond brown eyes, light freckles across nose and cheeks, sleek centre-parted low bun, small dark stud earring, "
        "bare shoulders. Do not slim, beautify or alter any feature. Unretouched dewy skin, visible pores, fine vellus "
        "hair, natural nails. ")
PLANT = ("a resurrection plant (Selaginella lepidophylla) fully unfurled into an open rosette of fresh green fern-like "
         "fronds, about 14 cm across, ")

JOBS = [
    ("C1-ingredient-hero", "3:4", ["pack", "K4", "K1b"],
     "Campaign key visual, 85mm, eye level slightly above. Image 1 is the product, image 2 the plant and set, image 3 the "
     "light. " + PACK + "The bottle stands on a slab of warm pale limestone right beside " + PLANT +
     "a small glossy pool of milky serum at the rosette's centre and a few fine droplets on the fronds. The bottle is the "
     "hero, front and sharp, the plant just behind and to its left. " + LOOK),
    ("C2-model-kv", "3:4", ["A1", "S4b", "pack"],
     "Beauty campaign key visual, 85mm, chest-up. Images 1 and 2 are the model, image 3 the product. " + FACE +
     "She looks straight into the lens with calm, assured confidence and a hint of a closed-lip smile, chin slightly "
     "lifted. She holds " + PACK + "upright beside her cheek between thumb and two fingers, cap on, fingers clear of the "
     "label. The narrow slit of warm morning sun falls across her eyes and cheekbone, the rest of her face in soft "
     "light. Seamless white background with a soft shadow. " + LOOK),
    ("C3-texture-swatch", "3:4", ["pack", "K6", "K1b"],
     "Texture still life, 100mm macro, 30 degrees above. Image 1 is the product, image 2 the serum texture, image 3 the "
     "set and light. A single generous swirl swatch of milky serum lies on a polished pale-teal acrylic block, its "
     "satin surface catching the sun, a soft ridge where the swirl ends. Behind it, slightly soft, stands " + PACK +
     SERUM + LOOK),
    ("C4-ecom-square", "1:1", ["pack", "K1b"],
     "E-commerce hero, 100mm, straight on at label height. Image 1 is the product, image 2 the set and light. " + PACK +
     "The bottle, cap on, stands centred on a polished pale-teal acrylic cube against a seamless white wall; the narrow "
     "sun slit crosses the frosted cap so it glows, one crisp shadow on the wall to the right. Generous even margins. "
     + LOOK),
    ("C5-flatlay", "1:1", ["pack", "K3", "K4"],
     "Overhead flat lay, 50mm, top-down. Image 1 is the product, images 2 and 3 the plant before and after. On a slab "
     "of warm pale limestone: " + PACK + "lying on its back, label up and readable, cap off beside it; on the left a dry "
     "curled brown resurrection plant; on the right the same plant fully unfurled and green; between them three milky "
     "serum pearls in a line. Hard morning sun from the left casting crisp parallel shadows. " + LOOK),
    ("C6-web-banner", "16:9", ["A1", "S4b", "pack"],
     "Wide web banner, 50mm, waist-up. Images 1 and 2 are the model, image 3 the product. " + FACE +
     "She stands on the left third of the frame against a seamless white wall, eyes closed, chin lifted toward the sun, "
     "a calm half-smile, holding " + PACK + "loosely at her collarbone, label to camera. The narrow slit of warm "
     "morning sun crosses her face and the wall. The right half of the frame is clean, empty white wall with the sun "
     "slit, for copy. " + LOOK),
]

jobs = []
for label, ar, refs, prompt in JOBS:
    jobs.append({"label": label, "kind": "image", "body": {
        "model": "seedream-5.5", "aspect_ratio": ar, "resolution": "2k", "n": 1,
        "files": [f"{R}/{r}.png" for r in refs], "prompt": prompt}})
json.dump(jobs, open(OUT, "w"), indent=1)
print(len(jobs), "jobs")
