"""Summer Scoop: a SkinBell UltraSmart image campaign in the style of reel DfmuKxXseeb (see ref-analysis.md).
The product is styled as a summer-dessert ingredient, the way the reference styles a lip balm as a pastry
ingredient: glossy editorial food photography, a palette taken from the pack (orange, sunflower yellow, the
white lotion) on deep rust, apricot and sunflower backdrops, one still per beat.

  python3 build.py jobs            -> jobs.json   (run with studio/tools/poyo_run.py)

Product shots: Kling 4.0 Image on Poyo with the pack photo as the reference, 2K. Shots with no product
(the hook laptop and two triptych panels): Seedream 5.5 text-to-image. The hook screen and the triptych are
composited locally (compose.py), not generated, so the grid shows our real campaign images.
Brand safety: the product is never in a mouth or on food being eaten; it sits beside or on the dessert.
"""
import json, sys

PRODUCT = "https://d2ol7oe51mr4n9.cloudfront.net/user_34RquSMrzmMt9lWEZH7LYB2OCR6/910551f6-1b0b-47cd-8d83-d8721bbfb06e.png"

PROD = ("The product in the reference image is the real SkinBell UltraSmart SPF 50+ PA+++ sunscreen: a translucent orange "
        "airless pump bottle with a translucent orange overcap and a yellow label. Copy its shape, colours, proportions and every "
        "word and mark of the label exactly from the reference image; never invent, change, mirror or blur any text. "
        "STRICT PRODUCT SCALE LOCK: the bottle is about 13 cm tall and 3.5 cm wide, a slim cylinder a little longer than a palm; "
        "it keeps that size next to fruit, biscuits, spoons and hands. ")
LOTION = "The sunscreen itself is a smooth, thick, glossy pure-white lotion. "
FOOD = ("A real editorial still-life photograph for a premium beauty brand's summer campaign, styled like high-end dessert food "
        "photography: shot on a medium-format camera with a 100 mm lens, one large soft key light from the side with crisp "
        "specular highlights, natural fall-off into rich shadow, a soft fill. Real food textures: crumbs, juice beads, "
        "condensation, tiny natural imperfections. Rich but true colour, not oversaturated. ")
REAL = ("Real photograph, not CGI, not an illustration: real depth of field, slight lens softness at the edges, fine film grain, "
        "faint fingerprints and micro scratches on the plastic. No added text, no logos other than the product label, no watermark.")

# name: (model, size, product?, prompt)
SHOTS = {
 "H0-laptop": ("seedream-5.5", "9:16", False, "A real photograph of an open silver laptop standing on a table draped in deep "
   "rust-red velvet, in a dark room; the wall behind glows a deep warm red-orange, falling to near black at the edges. Low camera, "
   "front-on: the screen faces the camera straight on, parallel to the lens, in the middle third of the frame, the keyboard in "
   "the lower third. The screen is switched on and shows a plain, evenly lit pure white display with nothing on it. The upper "
   "third of the frame is empty glowing wall. Moody, cinematic, warm, real reflections on the aluminium. "),
 "C1-flatlay": ("kling-4.0-image", "9:16", True, FOOD + "Top-down flat lay. The bottle, overcap on, lies on a diagonal, label "
   "up and readable, nestled in deep folds of glossy tangerine satin inside a shallow round bowl, beside two halved blood "
   "oranges with glistening flesh and a glossy mango cheek scored into cubes; one small dollop of white lotion on the satin. "
   "Deep rust-red backdrop at the frame edges. The bottle fills about 40% of the frame height. "),
 "C2-wink": ("kling-4.0-image", "9:16", True, "A real beauty campaign close-up photograph, beauty-dish light, warm apricot "
   "seamless backdrop. A young South Asian woman with a medium wheatish complexion, dark brown hair pulled back, laughs with her "
   "mouth open, winking one eye and scrunching her nose playfully. With both hands she holds the bottle horizontally just under "
   "her chin, label facing the camera and readable, overcap on; her fingers frame her cheeks; thin gold rings. A single small "
   "dot of white sunscreen lotion sits on her cheekbone. Real, unretouched skin: visible pores, fine peach fuzz, faint freckles, "
   "a natural sheen, natural teeth and lip texture; never smoothed, never airbrushed. Tight crop: forehead edge to chin, hands "
   "at the frame edges. "),
 "C3-float": ("kling-4.0-image", "9:16", True, FOOD + "Two of the bottles float in mid-air against a seamless warm apricot "
   "backdrop, one above the other, tilted in opposite directions on diagonals, labels facing the camera and readable. The upper "
   "bottle has its overcap off: a thick, heavy, glossy ribbon of white lotion pours down from above the frame onto its pump head "
   "and overflows down the collar in a slow drip. The lower bottle has its overcap on. Soft shadows on the backdrop. Nothing else "
   "is in the frame: no hands, no spoons, no food. "),
 "C4-swoosh": ("kling-4.0-image", "9:16", True, FOOD + "Frame-filling close-up from above at a slight angle: a heap of glossy "
   "sliced mango, halved apricots and orange segments beaded with juice, with a thick, creamy palette-knife swoosh of white "
   "lotion spread across them like whipped butter. The bottle lies on a diagonal across the swoosh, overcap on, label up and "
   "readable, the lotion around it, never covering the label. "),
 "C5-nozzle": ("kling-4.0-image", "9:16", True, FOOD + "Extreme macro of only the top of the bottle with the overcap off: the "
   "translucent orange airless pump head and its collar fill the frame. A thick, glossy pearl of white lotion oozes from the "
   "nozzle and runs down over the side of the pump head in one slow, heavy drip. The label is out of frame below. Dark "
   "rust-red backdrop with a soft gradient; backlight makes the orange plastic glow. Razor-thin focus on the nozzle. "),
 "C6a-swirl": ("seedream-5.5", "16:9", False, FOOD + LOTION + "Macro of thick, glossy white lotion swirled in a small "
   "translucent orange glass dish, a flat white cosmetic spatula lifting a soft glossy peak from it; soft cream-yellow linen "
   "behind. "),
 "C6b-hold": ("kling-4.0-image", "16:9", True, "A real beauty campaign photograph on a seamless sunflower-yellow backdrop, soft "
   "large-source light. A hand with a medium wheatish complexion and short neutral nails holds the bottle horizontally across "
   "the frame between thumb and fingers, overcap on, label facing the camera and readable; real skin with fine lines and "
   "knuckle creases. "),
 "C6c-swatch": ("seedream-5.5", "16:9", False, FOOD + LOTION + "Macro of one glossy, softly peaked dollop of white lotion "
   "on the tip of a plain white cosmetic spatula with nothing written on it, held in from the right side of the frame, against "
   "a seamless warm apricot backdrop. Nothing else in the frame. "),
 "C7-sandwich": ("kling-4.0-image", "9:16", True, FOOD + "Frame-filling close-up: the bottle lies on a diagonal from "
   "lower left to upper right at about 35 degrees, overcap on, label facing the camera and readable, resting on a thick scoop "
   "of vanilla ice cream between crumbly golden butter biscuits, soft orange sorbet around it; at the bottom of the frame a "
   "silver dessert spoon lifts a scoop of mango sorbet. The ice cream is just starting to soften. "),
 "C8-drizzle": ("kling-4.0-image", "9:16", True, FOOD + "The bottle stands upright, overcap on, label facing the camera and "
   "readable, nestled among scoops of vanilla ice cream and mango sorbet in a silver sundae bowl. A thick glossy stream of "
   "golden apricot syrup pours from above the frame onto the top of the overcap and runs down over the cap and onto the scoops, "
   "never over the label. Seamless sunflower-yellow backdrop. "),
 "C9-stack": ("kling-4.0-image", "9:16", True, FOOD + "Table-height three-quarter view on a seamless soft peach "
   "backdrop: a sandwich of two thin golden shortbread biscuits about 6 cm wide with a pillow of torched meringue with toasted "
   "brown peaks and a glossy layer of orange curd between them. The bottle leans against the sandwich on a diagonal of about "
   "30 degrees, base on the table, overcap on, label facing the camera and readable; a few flakes of sea salt and crumbs on "
   "the table. "),
}


# Kling scrambles the label on a bottle lying horizontally; these crops (bottle only, 21:9) are re-lettered from the pack
# photo by an edit model, then pasted back into the still with studio/tools/pack_composite.py (box = the crop).
LOCK = ("Image 1 is a crop of a photograph with a sunscreen bottle in it; image 2 is the real product. Redraw only the printed "
        "label artwork on the bottle in image 1 so that every word, line, star and mark matches the label of image 2 exactly, "
        "turned with the bottle the way it would be printed on it. Keep everything else in image 1 exactly as it is: the same "
        "framing, size, angle, light, reflections, bottle shape, hands, fingers, skin and background.")
LOCKS = {   # name: (crop url on Poyo's CDN, box in the still)
 "C2-wink": ("https://cdn.tempfile.dev/files/20261205110545_52e3d92b8a368e472a77a2d9a351f8e2.png", (180, 1690, 1370, 2200)),
 "C6b-hold": ("https://cdn.tempfile.dev/files/20261205110545_838ae902322aea43e259c6a5a61ef37f.png", (250, 300, 2320, 1187)),
}


def lock(name, url):
    return {"label": f"{name}-lock", "body": {"model": "nano-banana-pro",
            "input": {"prompt": LOCK, "image_urls": [url, PRODUCT], "aspect_ratio": "21:9", "resolution": "2K"}}}


def job(name, model, size, product, prompt):
    inp = {"prompt": (PROD if product else "") + prompt + REAL, "size": size}
    if model == "kling-4.0-image":
        inp.update(resolution="2K", n=1)
    else:
        inp["resolution"] = "2K"
    if product:
        inp["image_urls"] = [PRODUCT]
    return {"label": name, "product": product, "body": {"model": model, "input": inp}}


if __name__ == "__main__" and sys.argv[1:] == ["jobs"]:
    jobs = [job(k, *v) for k, v in SHOTS.items()]
    json.dump(jobs, open("jobs.json", "w"), indent=1)
    jobs += [lock(k, u) for k, (u, _) in LOCKS.items()]
    json.dump(jobs, open("jobs.json", "w"), indent=1)
    print(len(jobs), "jobs -> jobs.json")
