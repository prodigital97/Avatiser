#!/usr/bin/env python3
"""Write the v2 MAGI-2 job list: one 4 s render per shot, director-style prompts, the approved still as reference 1.

  python3 -I make_jobs.py REF_DIR OUT_JOBS.json
REF_DIR holds the JPEG references: pack.jpg, face.jpg, K1b.jpg ... K8b.jpg (not in git).
"""
import json, sys

R, OUT = sys.argv[1], sys.argv[2]

HOUSE = (
    "Premium skincare commercial for Nu Skin Vitamin C Serum, shot on a large-format cinema camera with a cinema prime, "
    "true 1080p detail, crisp micro-contrast, fine natural film grain, no smoothing, no plastic skin, no AI sheen. "
    "Light: hard warm morning sun through a narrow slit from frame left with a soft white bounce for fill; the light "
    "pattern stays fixed and the subject moves through it, no flicker. Grade: neutral, clean whites, a teal and soft "
    "gold accent. ")
PACK = (
    "Product lock: the product is only ever the Nu Skin Vitamin C Serum 15 ml airless pump bottle exactly as in the "
    "product reference: teal-blue body, frosted translucent overcap, white pump, about 9 cm tall and 2.8 cm wide; the "
    "label text and logo stay sharp, unchanged and readable, the bottle never changes size or shape, no second bottle. ")
SERUM = "The serum is a milky-white lightweight lotion with a satin sheen. "
FACE = (
    "Face lock: she is exactly the woman in the face reference, identical in every frame: round soft face, full dark "
    "arched brows, almond brown eyes, light freckles across nose and cheeks, sleek centre-parted low bun, small dark stud "
    "earring, bare shoulders; unretouched dewy skin with visible pores and fine vellus hair, natural nails; no "
    "beautifying, no face change. ")
OPEN = ("Reference image 1 is the first frame and the look of this shot: open exactly on it, same composition, light, "
        "colours and set, then move as described. ")
END = ("One continuous take, no cuts, no transitions, no morphing, no new objects, no text, captions, logos or "
       "watermarks other than the product's own label.")

SHOTS = [
    ("V01-sun-slit", ["K1b", "pack"],
     "SHOT 1, SUN SLIT. 85mm on a motion-control arm, f/4. The teal-blue serum bottle, cap on, stands on a polished "
     "pale-teal acrylic cube against a seamless white wall, caught in the narrow slit of morning sun. Camera move: one "
     "slow, smooth arc of about 15 degrees to the right with a gentle push-in, easing in and out over the full four "
     "seconds; the label turns to face the lens squarely by the end. The frosted cap glows where the sun passes through; "
     "the bottle's crisp shadow stretches across the wall; a few fine dust motes drift slowly through the beam. "
     + PACK),
    ("V02-first-pearl", ["K2", "pack"],
     "SHOT 2, FIRST PEARL. 100mm macro on a slider, f/5.6, high-speed 120 fps slow motion. Extreme close-up of the white "
     "airless pump head on top of the teal bottle, cap off, her index fingertip resting on the pump. Camera move: a very "
     "slow push-in of about one centimetre. Beats: 0 to 1 second her fingertip rests, natural nail and skin texture "
     "sharp; 1 to 2.5 seconds she presses the pump down smoothly; 2.5 to 4 seconds a single round pearl of serum swells "
     "out of the nozzle and hangs, catching a bright highlight. " + SERUM + PACK),
    ("V03-dormant", ["K3"],
     "SHOT 3, DORMANT. 100mm macro, locked off on a geared head, f/8, high-speed 120 fps slow motion. A single dry "
     "resurrection plant (Selaginella lepidophylla), curled tightly into a closed brown-olive ball of fine, crisp, "
     "fern-like fronds, sits on a slab of warm pale limestone in the slit of morning sun, its shadow crisp on the stone. "
     "A single milky-white pearl of serum falls slowly from above, lands softly at the centre of the closed rosette and "
     "settles; on contact the tips of the innermost fronds give the first tiny twitch. No people, no product. " + SERUM),
    ("V04-awakening", ["K3", "K4"],
     "SHOT 4, AWAKENING. 100mm macro on a small crane, f/8, time-lapse feel compressed into four seconds. Start on the "
     "closed, dry resurrection plant exactly as reference image 1; end on the fully open green rosette exactly as "
     "reference image 2. Camera move: one slow rise with a gentle tilt down to look into the plant. Beats: the fronds "
     "uncurl outward one by one in an organic ripple from the outside in, turning from olive-brown to fresh vivid green, "
     "while a small glossy pool of milky serum spreads at the centre and fine droplets bead on the fronds. Real plant "
     "texture, every frond scale sharp, crisp sun shadows on the limestone. No people, no product."),
    ("V05-gold-inside", ["K5"],
     "SHOT 5, GOLD INSIDE. Probe macro lens inside the serum, f/11, high-speed 120 fps slow motion, backlit. Inside a "
     "milky-white lightweight lotion lit from behind, translucent golden oil beads of many sizes rise slowly and wobble "
     "from lower left to upper right; a few large beads cross the focal plane razor sharp with bright specular rims, the "
     "rest fall softly out of focus. Camera move: one slow diagonal drift up and to the right, matching the beads. Creamy "
     "white field with a warm glow and a faint teal reflection at one edge. No people, no product."),
    ("V06-ritual", ["K7", "face"],
     "SHOT 6, RITUAL. 85mm on a slider, f/2.8, three-quarter profile beauty close-up of the woman. Camera move: one slow "
     "push-in. Performance: 0 to 1.5 seconds her eyes are closed, a calm breath, the sun slit across her cheek; 1.5 to "
     "3 seconds the ring and middle fingertips of her right hand press a thin satin sheen of milky serum into her "
     "cheekbone, well below the eye, then lift away; 3 to 4 seconds a soft exhale and her chin lifts slightly toward the "
     "sun, lips softly parted. No bottle in frame. " + SERUM + FACE),
    ("V07-awake", ["K8b", "face", "pack"],
     "SHOT 7, AWAKE. 50mm on a gimbal at a low angle looking up, f/2.8. In the foreground her hand holds the serum bottle "
     "upright, cap on, label square to the lens and sharp; behind it, slightly soft, her face looks down into the lens. "
     "Camera move: one slow, low arc to the left that settles level and holds. Performance: 0 to 1 second her eyes find "
     "the lens; 1 to 2.5 seconds a relaxed closed-lip smile builds; 2.5 to 4 seconds she holds still, the bottle steady. "
     "Warm low morning sun behind her shoulder flares softly through the frosted cap; a few tiny serum pearls float "
     "slowly in the light. Bright white-to-pale-sky background. " + FACE + PACK),
]

jobs = []
for label, refs, body in SHOTS:
    prompt = OPEN + body + HOUSE + END
    jobs.append({"label": label, "kind": "video", "body": {
        "model": "magi-2", "duration": 4, "resolution": "1080p", "aspect_ratio": "9:16", "generate_audio": False,
        "prompt": prompt, "reference_images": [{"file": f"{R}/{r}.jpg"} for r in refs]}})
json.dump(jobs, open(OUT, "w"), indent=1)
print(len(jobs), "jobs,", sum(j["body"]["duration"] for j in jobs), "s")
