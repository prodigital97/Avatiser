#!/usr/bin/env python3
"""Olivia Ultra Protect + SPF 40, "Calm at Noon": Nano Banana Pro still jobs, Studio Coined method.

  python3 -I stills.py STAGE REF_DIR STILLS_DIR OUT_JOBS.json [LABEL,LABEL]      STAGE = A | B | C

REF_DIR holds pack.jpg (the front packshot from oliviabeauty.in, not in git). STILLS_DIR holds approved stills by label.
Stage A: the master anchor (img1), two takes.  Stage B: everything that branches off S01.  Stage C: edits of stage B.

Prompt modes (see FILM.md):
  1 master anchor: shot type + set geography + environment lock + light rig + material physics + camera
  2 re-anchored variant: attaches S01 for light and backdrop, says what is absent, pastes the rig verbatim
  3 micro-edit: 1-3 sentences on an approved still plus hard negative locks
The light rig is split from material physics so a shot without the tube never inherits tube-surface language.
"""
import json, sys

STAGE, R, S, OUT = sys.argv[1:5]

# Global studio rig: pasted verbatim into every mode-1 and mode-2 prompt.
RIG = ("Background: the same seamless warm peach-sand studio cyclorama, softly graded lighter toward the top, matte "
       "paper texture. Lighting: a soft diffused overhead softbox as the key with gentle top-down falloff; one crisp "
       "warm noon-sun spot from high upper left, hard-edged, casting short defined shadows; a thin warm apricot rim "
       "light from the rear tracing every edge and separating the subject from the background; a unified warm peach "
       "colour cast across the entire scene; no lighting source visible in frame.")
CAM65 = ("Shot on a 65mm lens, f/2.8, low ISO, 0-degree front angle, ultra-clean composition, high-resolution "
         "editorial skincare product photography. The overall aesthetic is sunlit, minimal, clean and premium.")
CAM100 = ("Shot on a 100mm macro lens, f/2.8, low ISO, ultra-clean composition, high-resolution editorial skincare "
          "photography. The overall aesthetic is sunlit, minimal, clean and premium.")
END = " No text, logos or watermarks anywhere other than the product's own label."

# Material physics: one block per subject, used only where that subject is in frame.
TUBE = ("The product is exactly the tube in the attached product photo: a soft-touch matte aqua-turquoise squeeze "
        "tube with a flat crimped top end, standing upright on its glossy orange cap, its front artwork (white Olivia "
        "script logo, orange band, chamomile-and-licorice illustration, round white SPF 40 badge) copied exactly from "
        "the photo, label square to camera and sharp. STRICT PRODUCT SCALE LOCK: the tube is about 13 cm tall and 4 cm "
        "wide; a chamomile flower head is about 2.5 cm across, so the tube stands about five flower heads tall; it "
        "never grows or shrinks. Matte tube surface with low reflectance and a faint satin sheen, a soft highlight on "
        "the glossy cap, a grounded diffused contact shadow beneath it, no harsh specular highlights. Only this one "
        "tube in frame. ")
CHAM = ("fresh German chamomile: white petals with fine veins and slightly translucent tips, domed yolk-yellow centres "
        "with visible tiny florets, thin feathery green leaves")
LICO = "dried licorice root sticks: woody, fibrous, golden-brown, with split ends and peeling bark"
CREAM = ("The sunscreen is a smooth, opaque, bright-white lightweight cream with a soft satin sheen; it holds soft "
         "peaks and ridges, with tiny air pockets and uneven glossy edges. ")
SKIN = ("Unretouched skin: visible pores, fine vellus hair catching the rim light, natural tone variation, tiny real "
        "marks; never oily, never airbrushed. ")
HAND = ("an Indian woman's well-groomed hand with warm medium-brown skin, short natural nails, visible knuckle "
        "creases and fine skin texture")

HERO = (
    "A close-up, high-quality studio product photograph of the attached sunscreen tube. " + TUBE +
    "The tube stands on top of a low organic mound of " + CHAM + ", growing densely out of fine warm sand with a few "
    "tufts of dry grass. The mound spreads horizontally across the lower centre of the frame with realistic texture, "
    "a few fallen petals and scattered sand grains. On the right side, three " + LICO + " lean against the mound, one "
    "snapped open to show its pale yellow fibrous core. One small glossy golden drop of jojoba oil rests on a "
    "chamomile petal beside the tube. In the foreground, a few chamomile flower heads, a few loose petals and a short "
    "piece of licorice root lie on the studio floor, out of focus. Do not clutter the foreground. The crisp noon-sun "
    "spot falls on the tube and the top of the mound; the chamomile's lacy shadow crosses the mound and the orange "
    "cap, never the label. The entire setup rests on the same studio floor. " + RIG + " " + CAM65 + END)

A = [("S01a-hero", ["pack"], HERO), ("S01b-hero", ["pack"], HERO)]

B = [
    # Family 1: reveal start frame (mode 3)
    ("S02-hidden", ["S01"],
     "Add tall fresh chamomile plants in the foreground covering the entire frame from top to bottom, their white "
     "flowers and feathery leaves very close to the lens and softly out of focus. Only part of the tube is visible "
     "through a gap, at a far distance and softly out of focus. Keep the same light, colours and background."),
    # Family 2: packaging (mode 3)
    ("S03-label-macro", ["S01", "pack"],
     "Create an extreme macro-shot of the tube's front, framed from the SPF 40 badge up to the logo, in the same "
     "environment and light as img1. Keep the label artwork, typography and colours exactly as in img2. Critical: Do "
     "not reposition the tube. Do not change the light."),
    ("S04-cap-macro", ["S01", "pack"],
     "Create an extreme macro-shot from a low angle with the focal point on the glossy orange cap where it rests in "
     "the chamomile, the lower part of the label above it, in the same environment setting as img1. Critical: Do not "
     "reposition the tube. Do not change the composition."),
    # Family 3: zero-product sensory (mode 2)
    ("S05-oil-petal", ["S01"],
     "An extreme close-up, high-quality studio photograph of a single " + CHAM + " flower head, filling the frame. "
     "One glossy clear-golden drop of jojoba oil sits near the tip of a petal, swelling, about to glide toward the "
     "yellow centre, with realistic viscosity and a bright refracted highlight. The tube is not visible. The shot is "
     "taken against the same background as img1; the surface beneath is not visible. Lighting is the same as in "
     "img1: " + RIG + " " + CAM100 + END),
    ("S06-cream-knife", ["S01"],
     "An extreme close-up, high-quality studio photograph of a thick swipe of sunscreen cream spread across a slab of "
     "warm pale sandstone by a polished steel palette knife. The knife has just lifted at the end of the swipe, its "
     "edge still touching the cream: soft raised ridges, a curled lip where the blade left, slight pressure "
     "variation along the trail. " + CREAM + "The tube is not visible. The shot is taken against the same background "
     "as img1. Lighting is the same as in img1: " + RIG + " " + CAM100 + END),
    ("S07-sunbeam-petals", ["S01"],
     "An extreme close-up, high-quality studio photograph of loose white chamomile petals drifting mid-air through a "
     "single crisp shaft of warm noon sunlight, a few petals sharp, most soft and out of focus, fine pollen motes "
     "glowing in the beam. Nothing else in frame: no tube, no flowers, no surface. The shot is taken against the same "
     "background as img1. Lighting is the same as in img1: " + RIG + " " + CAM100 + END),
    # Family 4: product x ingredient (mode 2)
    ("S08-tilt-float", ["S01", "pack"],
     "An extreme-macro, high-quality studio product photograph of the same sunscreen tube suspended mid-air, cap on, "
     "shot from a low-angle Dutch tilt with the tube rotated about 15 degrees clockwise. The tube dominates the frame "
     "vertically. A few loose chamomile petals hang in the air around it, softly out of focus. The label is exactly "
     "as in img2. The shot is taken against the same background as img1 but the surface beneath is not visible. "
     "Lighting is the same as in img1: " + RIG + " Matte tube surface with a faint satin sheen, soft highlight on the "
     "glossy cap, no harsh specular highlights. " + CAM65 + END),
    # Family 5: living scale (mode 3 with locks)
    ("S09-bee", ["S01", "pack"],
     "A single small honeybee has landed on the chamomile flower head nearest the tube, in perfect side profile "
     "facing left, wings folded, legs gripping the yellow centre, fine body hair and translucent veined wings "
     "visible. This is an edit of img1: keep the exact framing, crop, camera distance and angle of img1, with the "
     "tube at the same size and position and every flower, root and grain of sand where it is; only add the bee. "
     "Critical: Do not reposition the tube. Do not zoom out. Do not change the composition, light or set. Keep the "
     "label exactly as in img2."),
    # Family 5: ritual, hard action frame first (mode 2)
    ("S10-squeeze", ["S01", "pack"],
     "An extreme close-up, high-quality product photograph of the attached tube held in " + HAND + ". She holds the "
     "tube upside down from the bottom of the frame, the orange cap open, gently squeezing; a generous pearl of white "
     "sunscreen cream is emerging from the nozzle and hangs from it, captured frozen. " + CREAM + "The label faces the "
     "camera, uncovered by her fingers, artwork exactly as in img2. The tube and hand are partly visible with the "
     "focal point on the cream. The shot is taken against the same background as img1 and the studio surface is not "
     "visible. Lighting is the same as in img1: " + RIG + " STRICT PRODUCT SCALE LOCK: the tube is about 13 cm long "
     "and 4 cm wide, about the length of her palm and fingers together. " + CAM100 + END),
    # Family 5: human payoff, tight crop (mode 2)
    ("S12-skin", ["S01"],
     "An extreme close-up, high-quality beauty photograph cropped tightly on the cheekbone, jawline and side of the "
     "neck of an Indian woman in her late twenties with warm medium-deep brown skin, golden undertone, and a small "
     "mole near the jaw. Two fingertips press and blend a short stripe of white sunscreen cream along her "
     "cheekbone: half already blended into a sheer veil, half still a soft white streak. The crisp noon-sun spot "
     "falls across her cheek. " + SKIN + "Natural short nails. No eye and no product in frame. The shot is taken "
     "against the same background as img1. Lighting is the same as in img1: " + RIG + " " + CAM100 + END),
]

C = [
    ("S08b-oil-on-tube", ["S08-tilt-float", "pack"],
     "From the top of the frame, a single small drop of clear golden jojoba oil is about to fall onto the tube. From "
     "the tube's crimped top end a few thin streaks of golden oil glide down the turquoise surface beside the label, "
     "never over the logo or the SPF badge. Keep the label exactly as in img2. Critical: Do not reposition the tube. "
     "Do not change the composition."),
    ("S11-hold", ["S10-squeeze"],
     "Reposition the hand holding the open tube: it holds the tube in exactly the same orientation but is not "
     "squeezing, and no cream is coming out of the nozzle. Keep everything else exactly the same."),
]

ONLY = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else None
jobs = []
for label, refs, prompt in {"A": A, "B": B, "C": C}[STAGE]:
    if ONLY and label not in ONLY:
        continue
    files = [f"{R}/pack.jpg" if r == "pack" else f"{S}/{r}.png" for r in refs]
    jobs.append({"label": label, "kind": "image", "body": {
        "model": "nano-banana-pro", "aspect_ratio": "9:16", "resolution": "4k", "n": 1,
        "files": files, "prompt": prompt}})
json.dump(jobs, open(OUT, "w"), indent=1)
print(len(jobs), "jobs, est $%.2f" % (0.03 * len(jobs)))
