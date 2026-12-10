#!/usr/bin/env python3
"""NOAK "The Line That Stays": social media still package, Nano Banana Pro on ArgoLink, 4K at 4:5 (feed native;
square and story crops are made from these in post).

  python3 -I social.py REF_DIR STILLS_DIR OUT_JOBS.json [LABEL,LABEL]

REF_DIR: pack.jpg (3-panel sheet from the brand packshot) and model.jpg (the client's Soul 2.0 model); not in git.
STILLS_DIR: approved film stills by label (S01.png = product hero, the set and light reference).
Model shots: img1 = model photo (identity only), img2 = pack sheet when the pen is in frame.
Product shots: img1 = S01 hero (set, light, grade), img2 = pack sheet.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import *  # RIG, CAM65/85/100, END, PEN, INK, WATER, FACE, LOOK, SKIN, SAME_FACE

R, S, OUT = sys.argv[1:4]
ONLY = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None

PEN2 = PEN.replace("the attached product sheet", "img2")
HAND = "Natural short nails with a clean nude finish, visible knuckle creases, true skin tone, a relaxed correct grip. "
SET = "The shot is taken against the same background as img1. Lighting is the same as in img1: " + RIG + " "
DARK = ("Background: a deep, near-black charcoal void with a faint warm falloff behind the subject. Lighting: a single "
        "tall strip softbox at camera left drawing one long clean gradient highlight down the metal, a thin warm "
        "rose-gold rim from behind, everything else falling to black; low-key, high contrast, no visible light source. ")

SHOTS = [
    # ---------- Model (identity from img1) ----------
    ("M1-hero-pen", ["model", "pack"],
     "A chest-up beauty portrait of the woman in img1, body turned slightly, face three-quarter to camera, holding the "
     "capped eyeliner pen from img2 upright between her thumb and first two fingers just beside her cheekbone, the "
     "pen's printing facing the camera and fully visible. " + SAME_FACE + LOOK + "She looks straight into the lens with "
     "a calm, assured gaze, lips softly closed. " + PEN2 + HAND + SKIN + RIG + " " + CAM85 + END),
    ("M2-profile-wing", ["model"],
     "A tight side-profile beauty portrait of the woman in img1 from the collarbone up, chin lifted slightly, eyes "
     "softly closed, so the sharp jet-black winged liner reads as one clean graphic line against her lid and flicks up "
     "toward her temple. " + SAME_FACE + LOOK + INK + "The rim light traces her profile, lashes and the gold huggie "
     "hoop. " + SKIN + RIG + " " + CAM85 + END),
    ("M3-splash-proof", ["model"],
     "A beauty close-up of the woman in img1 from the chin to the top of the head, captured a split second after she "
     "has splashed clear water onto her face: water droplets fly off her skin and bead on her cheeks, lashes and "
     "lids, a thin stream runs down from her temple, her eyes are open and looking into the lens. The jet-black winged "
     "liner on both eyes stays perfectly crisp and unsmudged under the water. " + SAME_FACE + INK + WATER + "Wet skin "
     "with true highlights, " + SKIN + RIG + " High-speed flash freezing every droplet. " + CAM85 + END),
    ("M4-editorial-seated", ["model", "pack"],
     "A three-quarter-length editorial fashion-beauty photograph of the woman in img1 sitting on a low ivory plaster "
     "cube, leaning forward with her forearms on her knees, wearing an ivory silk-satin shirt open at the collar with "
     "the sleeves pushed up, high-waisted black wide-leg trousers, a thin gold herringbone chain and small gold huggie "
     "hoops. Her right hand hangs loosely holding the capped pen from img2, printing toward the camera. She looks into "
     "the lens with a level, confident gaze. " + SAME_FACE + "Make-up: a sharp graphic jet-black winged liner, nude "
     "glossy lips, dewy skin. " + PEN2 + HAND + SKIN + RIG + " Shot on a 50mm lens, f/4, low ISO, eye level, "
     "high-resolution editorial photography; minimal, graphic, clean and premium." + END),
    ("M5-mirror-apply", ["model", "pack"],
     "A beauty photograph of the woman in img1 drawing her liner in a small round frameless mirror that she holds in "
     "her left hand: the camera looks over her shoulder, her face is seen in the mirror, sharp, her right hand holds "
     "the uncapped pen from img2 with its fine tip at the outer corner of her upper lash line, finishing the wing. Her "
     "own shoulder and the ivory satin shirt are soft in the foreground. " + SAME_FACE + PEN2 + INK + HAND + SKIN + RIG +
     " " + CAM85 + END),
    ("M6-lying-overhead", ["model", "pack"],
     "An overhead beauty photograph looking straight down at the woman in img1 lying on her back on softly rumpled "
     "ivory silk satin, framed from the top of her head to her collarbones, her face turned up to the camera, eyes "
     "open, a calm gaze. The capped pen from img2 lies on the satin beside her cheek, parallel to her face, printing "
     "up and readable. " + SAME_FACE + LOOK + PEN2 + SKIN + "Soft overhead light with a gentle falloff toward the "
     "edges, warm ivory colour cast. " + CAM85 + END),
    ("M7-hand-frame", ["model", "pack"],
     "A tight beauty close-up of the woman in img1 framed from mid-forehead to mid-cheek, one hand raised beside her "
     "face with two fingers lightly touching her temple, holding the capped pen from img2 between those fingers so it "
     "rests vertically beside her winged eye, printing facing the camera. One eye looks into the lens, the jet-black "
     "wing crisp. " + SAME_FACE + PEN2 + INK + HAND + SKIN + RIG + " " + CAM100 + END),
    ("M8-gaze-up", ["model"],
     "A beauty close-up of the woman in img1 from the brows to the lips, head tilted slightly down while her eyes look "
     "up into the lens, so both upper lids and the two sharp symmetrical jet-black winged liner flicks are clearly "
     "visible. " + SAME_FACE + INK + "Bare dewy skin, nude glossy lips. " + SKIN + RIG + " " + CAM100 + END),
    # ---------- Close-ups ----------
    ("C1-eye-down", ["model"],
     "An extreme macro of one eye of the woman in img1, looking down so the whole upper lid is visible, framed from "
     "the brow to the upper cheek: the jet-black liner hugs the lash line, thin at the inner corner and building to a "
     "bold lifted wing at the outer corner. Every lash and brow hair sharp. " + SAME_FACE + INK + SKIN + RIG + " " +
     CAM100 + END),
    ("C2-natural-line", ["model"],
     "An extreme macro of one open eye of the woman in img1 looking just past the lens, wearing a fine, natural "
     "jet-black line drawn tight along the upper lash line with no wing, sharp and even, the everyday look. "
     + SAME_FACE + INK + "Bare lid, groomed brow, " + SKIN + RIG + " " + CAM100 + END),
    ("C3-swatch-water", ["model"],
     "A close-up of the back of a woman's hand and wrist, the same warm olive-tan medium skin as the woman in img1, "
     "resting on ivory silk satin. Across the back of the hand are four parallel jet-black eyeliner swatch strokes "
     "drawn left to right, from a hair-fine line to a bold line, each with a crisp tapered end. Clear water droplets "
     "rest on and between the strokes as round beads; the strokes beneath stay perfectly crisp, with no grey bleed. "
     + INK + WATER + HAND + "Unretouched skin with fine lines and vellus hair. No pen in frame. " + RIG + " " + CAM100 +
     END),
    ("C4-smudge-test", ["model", "pack"],
     "A close-up of a woman's two hands, the same warm olive-tan medium skin as the woman in img1: her index fingertip firmly swipes across a bold jet-black "
     "eyeliner stroke on the inside of her other wrist, and the stroke stays perfectly intact and sharp, no smear on "
     "the skin or the fingertip. The uncapped pen from img2 rests on the ivory satin below, printing up. " + INK + PEN2 +
     HAND + "Unretouched skin. " + RIG + " " + CAM100 + END),
    ("C5-tip-lashline", ["model", "pack"],
     "An extreme macro, from the side, of the fine black felt tip of the pen from img2 touching the upper lash line of "
     "the woman in img1 at the outer corner of her closed eye, a crisp jet-black line trailing behind it; lashes, lid "
     "texture and the tip's fibres all sharp, very shallow depth of field. " + SAME_FACE + INK + SKIN + RIG + " " +
     CAM100 + END),
    # ---------- Product ----------
    ("P1-flatlay", ["S01", "pack"],
     "An overhead flat-lay, high-quality studio product photograph looking straight down: the eyeliner pen lies "
     "diagonally on softly rumpled ivory silk satin with its cap resting beside it, printing up and readable; at the "
     "lower right a small slab of honed black marble; at the upper left a sheet of thick ivory cotton paper with one "
     "sharp jet-black wing stroke; a pair of small gold huggie hoops; a few clear water droplets on the marble and "
     "paper. Generous negative space. " + PEN + INK + WATER + SET + CAM65 + END),
    ("P2-dark-hero", ["S01", "pack"],
     "A low-key, high-contrast studio product photograph of the eyeliner pen, capped, standing upright on a small "
     "block of honed black marble, the pen's printing facing the camera; a few clear water droplets on the marble "
     "catch pinpoints of light. Keep the pen exactly as in img1 and img2 but replace the light and background. "
     + PEN + WATER + DARK + CAM65 + END),
    ("P3-water-dip", ["S01", "pack"],
     "A high-quality studio product photograph of the eyeliner pen, capped, standing upright and half submerged in a "
     "shallow, perfectly clear rectangular glass vessel of water, the waterline crossing the lower barrel; tiny air "
     "bubbles cling to the submerged metal, the refraction shifts the lower barrel slightly, the printing above the "
     "water faces the camera and reads clearly. " + PEN + "Glass with true refraction and clean edges. " + SET + CAM65 +
     END),
    ("P4-strokes", ["S01", "pack"],
     "An overhead studio product photograph: a sheet of thick ivory cotton paper filled with a study of jet-black "
     "eyeliner strokes drawn with the pen: a row of wings from hair-fine to bold, each with a crisp tapered tail, "
     "arranged in a neat grid like a calligraphy practice sheet. The uncapped pen lies across the bottom of the sheet, "
     "its printing up, cap beside it. No letters or words drawn on the paper. " + PEN + INK + SET + CAM65 + END),
    ("P5-in-hand", ["S01", "pack"],
     "A clean e-commerce style studio photograph of a woman's hand, warm olive-tan medium skin, holding the capped "
     "eyeliner pen upright between thumb and fingers at the centre of the frame, the pen's full printing facing the "
     "camera, sharp and readable; only the hand and wrist in frame against the plain background. " + PEN + HAND +
     SET + CAM65 + END),
    ("P6-droplets-macro", ["S01", "pack"],
     "An extreme-macro studio product photograph of the eyeliner pen lying horizontally on a sheet of clear glass "
     "covered in hundreds of tiny clear water droplets, shot at a low grazing angle so the droplets in front fall into "
     "soft bokeh; the pen's printing faces the camera and is sharp. " + PEN + WATER + SET + CAM100 + END),
]

jobs = []
for label, refs, prompt in SHOTS:
    if ONLY and label not in ONLY:
        continue
    body = {"model": "nano-banana-pro", "aspect_ratio": "4:5", "resolution": "4k", "n": 1, "prompt": prompt,
            "files": [f"{R}/{r}.jpg" if r in ("pack", "model") else f"{S}/{r}.png" for r in refs]}
    jobs.append({"label": label, "kind": "image", "body": body})
json.dump(jobs, open(OUT, "w"), indent=1)
print(len(jobs), "jobs, est $%.2f" % (0.03 * len(jobs)))
