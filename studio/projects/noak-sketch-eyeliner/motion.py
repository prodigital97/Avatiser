#!/usr/bin/env python3
"""NOAK "The Line That Stays": MAGI-2 motion jobs, one 4 s render per shot (MAGI-2's minimum), 1080p 9:16.
Reference image 1 is the approved still and the first frame; a second still, where given, is the end frame.

  python3 -I motion.py FRAME_DIR OUT_JOBS.json [LABEL,LABEL]
FRAME_DIR: the approved stills as 1080x1920 JPEGs named by label (S01.jpg ... S11.jpg) plus pack.jpg and model.jpg.

Planned edit windows (all fit inside 4 s, so every clip renders at the 4 s minimum):
  V01 reveal 0.6-2.8 · V02 tip 1.0-2.4 · V03 barrel 0.6-2.2 · V04 uncapped 0.4-2.0 · V05 line-water 0.8-2.4
  V06 draw 0.4-3.0 · V07 wing macro 1.0-2.6 · V08 payoff 0.6-2.6.  Mist (S06) and the end card (S01) get a push in the edit.
"""
import json, sys

F, OUT = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None

HOUSE = ("Premium cosmetics commercial shot on a large-format cinema camera with a cinema macro prime, true 1080p "
         "detail, crisp micro-contrast, fine natural film grain, no smoothing, no plastic skin, no AI sheen. Light: the "
         "same warm ivory studio as the first frame, a large soft overhead source, a tall strip softbox at frame left "
         "making soft gradients on the polished rose-gold metal and a thin warm rim; the light stays fixed while the "
         "subject moves through it, no flicker. Palette: warm ivory, jet black and champagne rose-gold only. ")
PACK = ("Product lock: the only product is the NOAK Sketch Eyeliner pen exactly as in the first frame: a slim polished "
        "champagne rose-gold barrel about 14 cm long and 1 cm wide with thin black bands and a fine black felt sketch "
        "tip; its white printing stays sharp, unchanged and readable; the pen never changes size or shape; no second pen. ")
FACE = ("Face lock: she is exactly the woman in the first frame, identical throughout: same face, bone structure, "
        "brows, eyes, skin tone and sleek centre-parted bun; unretouched skin with visible pores and fine vellus hair, "
        "natural nails; no beautifying, no face change. ")
LINE = "The liner is a crisp, matte jet-black line that never smears, bleeds, feathers or softens. "
OPEN = ("Reference image 1 is the first frame and the look of this shot: open exactly on it, same composition, light, "
        "colours and set, then move as described. ")
END = ("One continuous take, no cuts, no transitions, no morphing, no new objects, no text, captions, logos or "
       "watermarks other than the pen's own printing.")

SHOTS = [
    ("V01-reveal", ["S02", "S01"],
     "SHOT 1, REVEAL. 65mm on a slider, f/4. Reference image 2 is the last frame. A fold of ivory satin fills the "
     "foreground; camera move: one slow, smooth slide to the right and forward past the satin, which falls away out of "
     "frame, landing exactly on the composition of reference image 2: the capped pen upright on the black marble block "
     "with its printing to camera. Water droplets on the marble glint. " + PACK),
    ("V02-tip", ["S03"],
     "SHOT 2, SKETCH TIP. 100mm macro, locked off, f/5.6, high-speed 120 fps slow motion. The fine black felt tip of "
     "the uncapped pen. Beats: 0 to 1.5 seconds the tip is still, every fibre sharp; 1.5 to 3 seconds a tiny glossy "
     "bead of black ink swells at the point and catches a highlight; 3 to 4 seconds it holds. Camera: a very slow "
     "push-in of about one centimetre. " + PACK),
    ("V03-barrel", ["S04"],
     "SHOT 3, BARREL. 100mm macro on a slider, f/5.6, high-speed 120 fps slow motion. The pen lies diagonally on ivory "
     "satin, beaded with clear water droplets. Camera: one slow slide along the barrel toward the cap. Beats: one "
     "droplet above the printing slowly runs down the polished barrel, passing beside the printing without covering or "
     "distorting it, and gathers at the edge; the other droplets stay put. " + PACK),
    ("V04-uncapped", ["S07"],
     "SHOT 4, UNCAPPED. 65mm, f/4, high-speed 120 fps slow motion. The uncapped pen floats mid-air at its Dutch tilt, "
     "the cap floating beside it. Beats: the pen turns very slowly about its long axis by about 15 degrees, keeping its "
     "printing to camera; the cap drifts a few centimetres away; the water droplets around them drift and wobble "
     "slowly. Camera: a gentle push-in. " + PACK),
    ("V05-line-water", ["S05"],
     "SHOT 5, LINE MEETS WATER. 100mm macro, overhead, locked off, f/8, high-speed 120 fps slow motion. A single "
     "painted jet-black wing stroke on ivory cotton paper. Beats: 0 to 1 second still; 1 to 2.5 seconds one clear water "
     "droplet falls from above and lands on the black stroke, splashing into a few tiny beads that sit on the surface "
     "as perfect domes; 2.5 to 4 seconds the beads settle and the stroke beneath stays crisp, with no grey bleed into "
     "the paper. No pen, no people. " + LINE),
    ("V06-draw", ["S09", "S08"],
     "SHOT 6, DRAW. 100mm macro, locked off, f/4. Reference image 2 is the last frame. Her eye is softly closed; her "
     "hand holds the uncapped pen like a pencil with its tip at her upper lash line. Beats: 0 to 0.5 seconds still; "
     "0.5 to 3 seconds in one smooth, confident stroke the tip glides outward along the lash line and flicks up into "
     "the wing, leaving a crisp jet-black line exactly as in reference image 2; 3 to 4 seconds the tip rests at the end "
     "of the wing. The hand moves only along the lash line, the eye stays closed, the face does not move. "
     + LINE + FACE + PACK),
    ("V07-wing-macro", ["S11"],
     "SHOT 7, WING MACRO. 100mm macro, locked off, f/5.6. Her eye and sharp winged liner, a clear water bead resting on "
     "the lid. Beats: 0 to 1.5 seconds a slow blink, the eye closing and opening again; 1.5 to 3.5 seconds the water "
     "bead slides slowly down across the wing and rolls off at the outer corner; the black line beneath stays razor "
     "sharp; 3.5 to 4 seconds her gaze settles just past the lens. Camera: a very slow push-in. " + LINE + FACE),
    ("V08-payoff", ["S10"],
     "SHOT 8, PAYOFF. 85mm on a slider, f/2.8. Chest-up portrait, fine water droplets on her face, a calm assured gaze. "
     "Beats: 0 to 1 second still, a soft breath; 1 to 3 seconds one droplet runs slowly from the outer corner of her "
     "eye down past the winged liner, which stays perfectly crisp; 3 to 4 seconds a slow blink and her gaze returns to "
     "the lens. Camera: one slow push-in. Her expression stays calm; no smile. " + LINE + FACE),
]

jobs = []
for label, refs, body in SHOTS:
    if ONLY and label not in ONLY:
        continue
    jobs.append({"label": label, "kind": "video", "body": {
        "model": "magi-2", "duration": 4, "resolution": "1080p", "aspect_ratio": "9:16", "generate_audio": False,
        "prompt": OPEN + body + HOUSE + END, "reference_images": [{"file": f"{F}/{r}.jpg"} for r in refs]}})
json.dump(jobs, open(OUT, "w"), indent=1)
print(len(jobs), "jobs,", sum(j["body"]["duration"] for j in jobs), "s, est $%.2f" % (0.068 * 4 * len(jobs)))
