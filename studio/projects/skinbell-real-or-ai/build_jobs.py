"""Skinbell 'Real or AI?' — beauty recreation of a 4-shot, 7.7 s viral jewellery reel (reference: ref-analysis.md).
Same formula, product-specific props: sand, ice, a clothes peg (sun-day objects).\nBuilds Kie job files. Stage 1: four stills. Stage 2 (after the S2 still is approved): the S2 'after' still.
Stage 3: MAGI-2 clips for S2 (first+last frame) and S3."""
import json, sys
PRODUCT = "https://d2ol7oe51mr4n9.cloudfront.net/user_34RquSMrzmMt9lWEZH7LYB2OCR6/910551f6-1b0b-47cd-8d83-d8721bbfb06e.png"
REF = ("Reference 1 is the real product, the SkinBell UltraSmart SPF 50+ PA+++ sunscreen: a translucent orange airless pump bottle "
       "with a translucent orange overcap and a yellow label; copy its shape, colours and every word and mark of the label exactly "
       "from reference 1, never invent or change any text. ")
SCALE = "STRICT PRODUCT SCALE LOCK: the bottle is about 13 cm tall and 3.5 cm wide; it never grows or shrinks. "
REAL = ("Shot on a real medium-format camera, a real commercial set, not CGI: true translucency of the orange plastic, tiny real "
        "scuffs, real liquid physics, crisp physical shadows, natural depth of field, fine film grain. No added text, no logos other "
        "than the label, no watermark.")
DAY = ("Look: a bright luxury product commercial on a seamless matte white tabletop, hard direct sunlight from high upper left, "
       "crisp long shadows falling to the lower right, little rainbow prism glints and spectral caustics scattered on the white "
       "surface, clean cool-neutral whites. ")
DARK = ("Look: a moody luxury studio still, seamless backdrop in a deep burnt orange that falls to near-black amber at the edges, "
        "one hard spotlight from upper right, rich contrast, glossy specular highlights. ")
SHOTS = {
 "S1-bts": "Shot: a behind-the-scenes photo of a real product photoshoot, seen from a high angle over the set. On a white "
   "tabletop a small heap of golden beach sand has spilled from a little galvanised metal beach bucket lying on its side; the "
   "bottle lies in the sand, label facing up, next to tortoiseshell sunglasses. A woman's hand with short natural nails reaches "
   "in from the lower left, gently adjusting the bottle with her fingertips. Around the set: a large white softbox at the left "
   "edge, a crinkled silver reflector disc at upper right and another at lower left, a hot orange-gelled spotlight on a C-stand "
   "at the top, a soft brush, a spray bottle and a roll of black gaffer tape at the right. At the bottom centre a black mirrorless "
   "camera with a long lens on a tripod points at the set, its rear screen showing the orange bottle in the sand. Hard sun from "
   "upper left, real rainbow glints on the table. The upper third of the frame is calm and uncluttered (softbox and wall). "
   "The bottle is small in the frame, about one sixth of the frame height. ",
 "S2-before": DAY + "Shot: a high three-quarter top-down view of a beach-day still life on the white tabletop, arranged on a "
   "diagonal from upper left to lower right: tortoiseshell sunglasses with warm amber lenses, the bottle lying on its side with "
   "its label facing up and fully readable, and its translucent orange overcap lying beside it, throwing orange light and a "
   "small rainbow caustic onto the white surface. At the upper right corner, cut by the frame edge, a small galvanised metal "
   "beach bucket full of fine golden sand is tipping toward the products, the first grains spilling over its rim. The bottle "
   "fills about 35% of the frame height. ",
 "S3-ice": DARK + "Shot: a front-on, eye-level macro. The bottle stands upright, label facing the camera and fully readable, "
   "its overcap on, on a bed of glistening crushed ice; large clear ice cubes are stacked around its base, melting into "
   "small clear puddles. Fine condensation droplets bead on the cap and the upper bottle, a few starting to run "
   "down, and a thin cold mist curls up from the ice. Each ice cube catches a bright rim light against the dark orange backdrop. "
   "The bottle fills about 55% of the frame height. ",
 "S4-peg": DARK + "Shot: a front-on product still. A thin taut white cotton clothesline runs straight across the upper part of the "
   "frame. A plain wooden clothes peg clips the bottle by the very rim of its overcap so the bottle hangs straight down from the "
   "line, in the centre of the frame, label facing the camera and completely unobstructed, as if hung out to dry in the sun. "
   "The spotlight from upper right paints a bright oval on the backdrop behind the bottle and a crisp shadow of the bottle and "
   "peg to the lower left. The bottle fills about 45% of the frame height. ",
}
AFTER = ("Reference 1 is the exact first frame of this shot; keep the camera, framing, light, white table, sunglasses, overcap and "
   "the bottle identical, the bottle in exactly the same place and size, and its label exactly as in reference 2, the real product. "
   "Change only this: the metal beach bucket at the upper right has now fallen onto its side, and a long drift of fine golden sand "
   "has poured out across the white table from the upper right, flowing in soft dunes and rivulets around the sunglasses, the "
   "bottle and the overcap and banking up against them, with loose grains scattered and sparkling in the hard sun and crisp "
   "little shadows on every ridge. The sand never covers the label; the bottle stays clean. ")

def still(label, prompt, refs):
    return {"label": label, "stage": "final", "body": {"model": "seedream/5-5-image-to-image", "input": {
        "prompt": prompt, "image_urls": refs, "aspect_ratio": "9:16", "size": "2K", "output_format": "png"}}}

stage = sys.argv[1]
if stage == "stills":
    jobs = [still(k, REF + v + SCALE + REAL, [PRODUCT]) for k, v in SHOTS.items()]
elif stage == "after":            # argv[2] = URL of the approved S2-before still
    jobs = [still("S2-after", AFTER + SCALE + REAL, [sys.argv[2], PRODUCT])]
elif stage == "clips":            # argv[2..4] = S2-before, S2-after, S3-ice URLs
    s2a, s2b, s3 = sys.argv[2:5]
    tail = (" The bottle never moves, never turns and never changes size; its label stays sharp and unchanged. High-end product "
            "commercial, real-world physics, true colour, fine film grain. No people, no new objects, no added text.")
    jobs = [
     {"label": "S2-spill magi", "stage": "final", "body": {"model": "magi-2/image-to-video", "input": {
        "prompt": "Very slow push-in from above. The metal beach bucket at the upper right tips over and falls onto its side; fine "
          "golden sand pours out in a hissing stream and spreads across the white table in soft drifts and rivulets, flowing "
          "around the sunglasses, the bottle and the overcap, grains bouncing and sparkling in the hard sun. Sound: a light metal "
          "clink, then the soft hiss and patter of pouring sand; no music, no voices." + tail,
        "first_frame_url": s2a, "last_frame_url": s2b, "duration": 4, "resolution": "1080p", "generate_audio": True}}},
     {"label": "S3-ice magi", "stage": "final", "body": {"model": "magi-2/image-to-video", "input": {
        "prompt": "Locked-off camera with a very slow tilt up. Condensation droplets slide slowly down the cap and the "
          "upper bottle, one ice cube shifts and settles with a glint as it melts, and a thin cold mist drifts up past the bottle. "
          "Sound: a crisp ice crackle and a single water drip; no music, no voices." + tail,
        "first_frame_url": s3, "duration": 4, "resolution": "1080p", "generate_audio": True}}},
    ]
json.dump(jobs, open(f"jobs_{stage}.json", "w"), indent=1)
print(len(jobs), "jobs ->", f"jobs_{stage}.json")
