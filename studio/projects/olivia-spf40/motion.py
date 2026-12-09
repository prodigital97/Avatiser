#!/usr/bin/env python3
"""Olivia SPF 40, "Calm at Noon": Kling 3.0 clip jobs (first frame, or first + last frame), Studio Coined method.

  python3 -I motion.py FRAMES_DIR OUT_JOBS.json [LABEL,LABEL]
FRAMES_DIR holds the approved stills as JPEG (S01.jpg, S02-hidden.jpg, ...), not in git.

Every prompt has the same six blocks: 1 frame anchor, 2 hero static lock, 3 one physical action (timed beats where
there are two), 4 camera constraint, 5 product and label integrity, 6 look and anti-artifact guardrails.
"""
import json, sys

F, OUT = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None

STILL = ("The sunscreen tube remains completely still, fixed and stable in its exact position throughout the entire "
         "shot. ")
CAM = ("The camera performs only very subtle natural handheld micro-movements, with absolutely no zoom, no dolly, no "
       "reframing and no rotation. ")
LABEL = ("Preserve the exact tube shape, crimped end, orange cap, label artwork, typography and colours as in the "
         "source image, without any morphing, warping, stretching, flickering or distortion. ")
LOOK = ("Warm peach studio background, the same soft overhead light with a crisp noon-sun spot and a thin warm rim "
        "light, shallow depth of field, photorealistic macro cinematography, premium skincare commercial, smooth "
        "realistic motion. No sudden movements, no flicker, no object melting, no new objects, no text.")

CLIPS = [
    ("K01-reveal", "S02-hidden", "S01", 5,
     "Create a cinematic sunscreen reveal in a sunlit chamomile meadow built in a studio. 0-2s: dense tall chamomile "
     "stems and white flowers in the foreground sway softly and continuously in a gentle warm breeze, layered, with "
     "slight variations between foreground and background plants; the camera is almost static with subtle handheld "
     "micro-movements only; the tube stays mostly hidden behind the flowers. 2-5s: the breeze grows slightly stronger "
     "and the stems part in the centre; the tube is revealed standing on a low mound of chamomile, sand and licorice "
     "roots, while the camera pushes forward slowly with a smooth cinematic move combined with subtle handheld "
     "motion, ending exactly on the final frame. The flowers keep swaying gently throughout. Critical constraints: "
     "keep the tube perfectly stable and fixed in position. " + LABEL + "Realistic wind physics. " + LOOK),
    ("K02-petal-drift", "S07-sunbeam-petals", None, 4,
     "A cinematic macro shot of loose white chamomile petals and fine glowing pollen drifting slowly through a single "
     "crisp shaft of warm noon sunlight, immediately after a breeze. The petals tumble and float with realistic air "
     "resistance, some turning edge-on and catching the light, some drifting out of focus; the pollen motes swirl "
     "softly and dissolve into the air. No tube, hand or any other object in frame. " + CAM +
     "Elegant slow-motion feel. " + LOOK),
    ("K03-oil-petal", "S05-oil-petal", None, 4,
     "Ultra-realistic extreme macro of a single fresh chamomile flower against the warm peach background. The flower "
     "remains perfectly still, fixed and stable in its exact position throughout the shot. The clear golden drop of "
     "jojoba oil on the petal slowly swells, then glides down along the petal toward the yellow centre with realistic "
     "viscosity and gravity, leaving a thin glossy trail; tiny refracted highlights shift inside the drop. " + CAM +
     "Keep the flower shape, petals and florets perfectly intact without morphing, warping or flickering. " + LOOK),
    ("K04-turn", "S08-tilt-float", None, 4,
     "A luxury cinematic product shot of the sunscreen tube suspended in mid-air against the warm peach background. "
     "The tube slowly and smoothly rotates a few degrees on its vertical axis in a stable, elegant motion, keeping "
     "perfect balance and position in the frame, while a few loose chamomile petals drift slowly around it. Soft "
     "highlights glide naturally across the matte surface and the glossy cap. " + CAM + LABEL + LOOK),
    ("K05-oil-on-tube", "S08b-oil-on-tube", None, 4,
     "Ultra-realistic luxury product shot of the sunscreen tube, suspended in frame at the same tilted angle and "
     "composition as the source image. " + STILL + "From the top centre of the frame, the single drop of clear "
     "golden jojoba oil falls, lands softly on the tube's crimped top end, then glides down the turquoise surface; "
     "the existing thin oil streaks continue flowing downward in smooth, gravity-driven motion with realistic "
     "viscosity and subtle reflections. " + LABEL + CAM + LOOK),
    ("K06-bee-landing", "S01", "S09-bee", 5,
     "A luxury cinematic macro product shot of the sunscreen tube standing on a low mound of fresh chamomile, sand "
     "and licorice roots. " + STILL + "A soft warm breeze makes the chamomile flowers and dry grass sway gently and "
     "realistically. Around 1 second into the shot, a single small honeybee enters smoothly from the right side of "
     "the frame, flying naturally with a fast wing beat and soft wing motion blur along a slightly curved path, then "
     "lands gently on the chamomile flower nearest the tube by the end of the shot, matching the final frame exactly. "
     "The camera remains mostly locked off with only subtle handheld micro-movements. " + LABEL + LOOK +
     " No extra bees."),
    ("K07-cream-knife", "S06-cream-knife", None, 4,
     "Ultra-realistic macro of white sunscreen cream on a slab of warm pale sandstone. The polished steel palette "
     "knife slowly drags through the cream from right to left with slight natural hand-pressure variation, the thick "
     "cream building a raised curl along the blade edge and leaving soft ridges, tiny air pockets and uneven satin "
     "edges in its trail, then the blade lifts away and a soft peak relaxes. The stone stays perfectly still. " + CAM +
     "Realistic cream viscosity and resistance, no liquid splashing. " + LOOK),
    ("K08-squeeze", "S11-hold", "S10-squeeze", 4,
     "A human hand firmly and naturally holds the open sunscreen tube upside down in front of the warm peach "
     "background. At the beginning the tube is held steady toward the camera. Then the fingers slowly and naturally "
     "squeeze the tube, and a generous pearl of smooth white cream emerges from the nozzle and hangs from it, "
     "matching the end frame. The hand movement is subtle, refined and physically accurate; the tube flexes slightly "
     "under the fingers. " + LABEL + "Preserve the hand anatomy, skin texture and nails. " + CAM + LOOK),
    ("K09-skin-blend", "S12-skin", None, 4,
     "Ultra-realistic beauty close-up of a woman's cheekbone and jawline in warm noon sunlight. Her two fingertips "
     "slowly blend the white stripe of sunscreen into her cheek with small, gentle circular presses, the cream "
     "spreading thinly and turning into a sheer veil on the skin; her skin moves naturally under the fingers. She "
     "stays calm and still apart from one slow breath. Preserve the exact skin tone, pores, vellus hair and the mole "
     "near the jaw, without any smoothing, morphing or face change. " + CAM + LOOK),
    ("K10-label-light", "S03-label-macro", None, 4,
     "Extreme macro of the front of the sunscreen tube resting in the chamomile. " + STILL + "Only the light moves: "
     "the soft lacy shadow of a chamomile flower drifts slowly across the lower part of the tube as if a breeze moves "
     "a flower just out of frame, and the warm noon-sun highlight shifts gently across the matte turquoise surface. "
     "The flowers in front sway very slightly. " + LABEL + CAM + LOOK),
]

jobs = []
for label, start, end, dur, prompt in CLIPS:
    if ONLY and label not in ONLY:
        continue
    body = {"model": "kling-3.0", "duration": dur, "resolution": "1080p", "aspect_ratio": "adaptive",
            "generate_audio": False, "prompt": prompt, "start_image": {"file": f"{F}/{start}.jpg"}}
    if end:
        body["end_image"] = {"file": f"{F}/{end}.jpg"}
    jobs.append({"label": label, "kind": "video", "body": body})
json.dump(jobs, open(OUT, "w"), indent=1)
secs = sum(j["body"]["duration"] for j in jobs)
print(len(jobs), "clips,", secs, "s, est $%.2f at 1080p" % (secs * 0.1512))
