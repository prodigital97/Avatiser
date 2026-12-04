"""Skinbell 'Real or AI?' — beauty recreation of a 4-shot, 7.7 s viral jewellery reel (reference: ref-analysis.md).
Builds Kie job files. Stage 1: four stills. Stage 2 (after the S2 still is approved): the S2 'after' still.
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
 "S1-bts": "Shot: a behind-the-scenes photo of a real product photoshoot, seen from a high angle over the set. A white tabletop "
   "with a white coffee cup lying on its side and a glossy puddle of spilled coffee; the bottle lies on its side in the scene, "
   "label facing up, next to tortoiseshell sunglasses. A woman's hand with short natural nails reaches in from the lower left, "
   "gently adjusting the bottle with her fingertips. Around the set: a large white softbox at the left edge, a crinkled silver "
   "reflector disc at upper right and another at lower left, a C-stand with a spotlight with barn doors at the top, tweezers, "
   "makeup brushes and a roll of black gaffer tape at the right. At the bottom centre a black mirrorless camera with a long lens "
   "on a tripod points at the set, its rear screen showing the orange bottle in the coffee. Daylight studio, hard sun from upper "
   "left, real rainbow glints on the table. The upper third of the frame is calm and uncluttered (softbox and wall). "
   "The bottle is small in the frame, about one sixth of the frame height. ",
 "S2-before": DAY + "Shot: a high three-quarter top-down view of a morning still life on the white tabletop, arranged on a diagonal "
   "from upper left to lower right: tortoiseshell sunglasses with warm amber lenses, the bottle lying on its side with its label "
   "facing up and fully readable, and its translucent orange overcap lying beside it, throwing orange light and a small rainbow "
   "caustic onto the white surface. At the upper right corner, cut by the frame edge, a full white porcelain cup of black coffee "
   "with golden crema sits on the very edge of the scene, already tipping slightly toward the products. The bottle fills about "
   "35% of the frame height. ",
 "S3-glass": DARK + "Shot: a front-on, eye-level macro of a tall, wide, thin-walled clear crystal glass filled with golden "
   "champagne, its walls almost touching the left and right frame edges, the rim near the top of the frame. The bottle stands "
   "upright, fully submerged at the bottom of the glass, label facing the camera, its overcap on. Fine streams of tiny bubbles "
   "rise all around it and two large round air bubbles float up from the top of the cap. The glass edges catch a thin bright rim "
   "light; the champagne glows gold against the dark orange backdrop. The bottle fills about 55% of the frame height. ",
 "S4-tongs": DARK + "Shot: a front-on product still. A pair of matte black stainless-steel kitchen tongs stands vertically, rising "
   "from the bottom edge of the frame, its two arms slightly open. At the top of the tongs, the tips grip the bottle gently by its "
   "neck just under the pump head, so it hangs upright in the upper half of the frame, label facing the camera and completely "
   "unobstructed. The spotlight from upper right paints a bright oval on the backdrop behind the bottle and a hard specular line "
   "down the tongs. The bottle fills about 40% of the frame height. ",
}
AFTER = ("Reference 1 is the exact first frame of this shot; keep the camera, framing, light, white table, sunglasses, overcap and "
   "the bottle identical, the bottle in exactly the same place and size, and its label exactly as in reference 2, the real product. "
   "Change only this: the white coffee cup at the upper right has now fallen over onto its side, and a large glossy puddle of black "
   "coffee has flooded across the white table from the upper right, flowing in smooth rivers around the sunglasses, the bottle and "
   "the overcap and pooling against them, with fine golden crema foam at its edges and real reflections of the sun in it. The "
   "coffee never covers the label; the bottle stays clean and dry. ")

def still(label, prompt, refs):
    return {"label": label, "stage": "final", "body": {"model": "seedream/5-5-image-to-image", "input": {
        "prompt": prompt, "image_urls": refs, "aspect_ratio": "9:16", "size": "2K", "output_format": "png"}}}

stage = sys.argv[1]
if stage == "stills":
    jobs = [still(k, REF + v + SCALE + REAL, [PRODUCT]) for k, v in SHOTS.items()]
elif stage == "after":            # argv[2] = URL of the approved S2-before still
    jobs = [still("S2-after", AFTER + SCALE + REAL, [sys.argv[2], PRODUCT])]
elif stage == "clips":            # argv[2..4] = S2-before, S2-after, S3-glass URLs
    s2a, s2b, s3 = sys.argv[2:5]
    tail = (" The bottle never moves, never turns and never changes size; its label stays sharp and unchanged. High-end product "
            "commercial, real-world physics, true colour, fine film grain. No people, no new objects, no added text.")
    jobs = [
     {"label": "S2-spill magi", "stage": "final", "body": {"model": "magi-2/image-to-video", "input": {
        "prompt": "Very slow push-in from above. The full white coffee cup at the upper right tips over and falls onto its side; "
          "black coffee with golden crema gushes out and spreads fast across the white table in glossy rivers, flowing around the "
          "sunglasses, the bottle and the overcap, glinting in the hard sun. Sound: a porcelain clink, then a liquid gush and "
          "splatter; no music, no voices." + tail,
        "first_frame_url": s2a, "last_frame_url": s2b, "duration": 4, "resolution": "1080p", "generate_audio": True}}},
     {"label": "S3-glass magi", "stage": "final", "body": {"model": "magi-2/image-to-video", "input": {
        "prompt": "Locked-off camera with a very slow tilt up. Inside the glass, streams of tiny champagne bubbles rise "
          "continuously around the submerged bottle, and two large round air bubbles wobble up from the top of the cap to the "
          "surface; the champagne surface ripples gently. Sound: soft fizzing and a deep underwater bubble pop; no music, no "
          "voices." + tail,
        "first_frame_url": s3, "duration": 4, "resolution": "1080p", "generate_audio": True}}},
    ]
json.dump(jobs, open(f"jobs_{stage}.json", "w"), indent=1)
print(len(jobs), "jobs ->", f"jobs_{stage}.json")
