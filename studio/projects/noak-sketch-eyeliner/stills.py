#!/usr/bin/env python3
"""NOAK Eye'm All Yours Waterproof Sketch Eyeliner, "The Line That Stays": Nano Banana Pro still jobs.
Same method as olivia-spf40 (Studio Coined): one master still, branches, micro-edits. See FILM.md.

  python3 -I stills.py STAGE REF_DIR STILLS_DIR OUT_JOBS.json [LABEL,LABEL]      STAGE = A | B | C

REF_DIR: pack.jpg, a 3-panel sheet cut from the brand's own packshot (full pen, tip, base label), and model.jpg,
the client's model photo; neither in git.
STILLS_DIR: approved stills by label (S01.png, M01.png, ...).
Stage A: product master (S01), two takes. M01 is the client's model, a synthetic face they generated on
Soul 2.0, used as-is as the face reference (a casting master, M01a/M01b, was generated first and then replaced by the
client's model; CAST is kept for projects without one).
Stage B: branches off S01 and the model photo.  Stage C: the reverse-engineered start frame for the draw clip.
"""
import json, sys

STAGE, R, S, OUT = sys.argv[1:5]
ONLY = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else None

# Global studio rig: verbatim in every mode-1 and mode-2 prompt.
RIG = ("Background: the same seamless warm ivory studio cyclorama with a faint paper texture and a soft vertical "
       "gradient, lighter at the top. Lighting: a soft diffused overhead softbox as the key with gentle top-down "
       "falloff; a tall narrow strip softbox at camera left reflecting as one long clean gradient highlight on any "
       "metal; a thin warm rose-gold rim light from the rear separating the subject from the background; a unified "
       "warm ivory colour cast across the entire scene; no lighting source visible in frame.")
CAM65 = ("Shot on a 65mm lens, f/4, low ISO, 0-degree front angle, ultra-clean composition, high-resolution editorial "
         "beauty product photography. The overall aesthetic is minimal, graphic, clean and premium.")
CAM100 = ("Shot on a 100mm macro lens, f/4, low ISO, ultra-clean composition, high-resolution editorial beauty "
          "photography. The overall aesthetic is minimal, graphic, clean and premium.")
CAM85 = ("Shot on an 85mm portrait lens, f/2.8, low ISO, eye level, high-resolution editorial beauty photography. "
         "The overall aesthetic is minimal, graphic, clean and premium.")
END = " No text, logos or watermarks anywhere other than the product's own printing."

# Material physics: only where the subject is in frame.
PEN = ("The product is exactly the eyeliner pen in the attached product sheet: a slim cylindrical pen with a "
       "polished champagne rose-gold metallic barrel, a thin black band where the cap meets the body and another near "
       "the base, the white serif NOAK wordmark printed vertically along the barrel, a thin white looping line motif "
       "near the top of the cap, and small white capitals near the base, all copied exactly from the sheet. Uncapped, "
       "it shows a ridged black ferrule and a fine pointed black felt sketch tip. STRICT PRODUCT SCALE LOCK: the pen "
       "is about 14 cm long and 1 cm wide, like a slim fine-liner pen; it never grows or shrinks. Polished metal with "
       "soft gradient reflections and a warm rose-gold sheen, crisp edges, no blown-out hotspots, a grounded soft "
       "contact shadow. Only this one pen in frame. ")
INK = ("The liner is a jet-black, ultra-pigmented line with a satin-matte finish and a crisp, razor-sharp tapered "
       "edge. ")
WATER = ("Clear water droplets with true refraction and bright pinpoint highlights bead up on the surface without "
         "spreading. ")
FACE = ("an Indian woman in her late twenties with warm olive-tan medium skin and a golden undertone; an oval face "
        "with high, defined cheekbones and a softly tapered jaw; almond-shaped hazel-brown eyes; full, softly arched "
        "dark brows; a straight slim nose; full lips with a defined cupid's bow; a few faint freckles across the "
        "nose; dark brown hair pulled into a sleek centre-parted low bun with two loose face-framing strands and a few "
        "flyaways at the crown. ")
LOOK = ("Make-up: a sharp graphic jet-black winged liner on the upper lid, softly groomed brows, nude glossy lips, "
        "dewy skin. Wardrobe: an ivory silk-satin shirt open at the collar, a thin gold herringbone chain, small gold "
        "huggie hoops. ")
SKIN = ("Unretouched skin: visible pores, fine vellus hair catching the rim light, natural tone variation, tiny real "
        "marks; never airbrushed. ")
SAME_FACE = ("She is exactly the woman in img1: identical face, bone structure, features, eye colour, brows, skin tone "
             "and undertone, hair and styling. Take only her identity from img1, not its pose or flat light. ")

HERO = (
    "A close-up, high-quality studio product photograph of the attached eyeliner pen, capped, standing upright. " + PEN +
    "The pen stands on a small block of honed black marble placed at the centre of the frame. Behind and around the "
    "block, a length of ivory silk satin falls in soft, heavy folds with a liquid sheen. In front of the block lies a "
    "sheet of thick ivory cotton paper with one single sharp jet-black eyeliner wing stroke drawn across it, its tail "
    "tapering to a fine point; a few clear water droplets rest on the stroke and on the marble. " + INK + WATER +
    "In the foreground, a soft out-of-focus fold of the satin. Do not clutter the foreground. The entire setup rests "
    "on the same studio floor. " + RIG + " " + CAM65 + END)
CAST = (
    "A chest-up beauty portrait of " + FACE + LOOK + "She sits with her body angled slightly, one hand lightly "
    "touching her neck below the ear, chin slightly lowered, and looks straight into the lens with a calm, assured "
    "gaze and a hint of a closed-lip smile. " + SKIN + "Natural short nails. " + RIG + " " + CAM85 + END)

A = [("S01a-hero", ["pack"], HERO), ("S01b-hero", ["pack"], HERO)]

B = [
    # Family 1: reveal start frame (mode 3)
    ("S02-hidden", ["S01"],
     "Add a flowing length of ivory silk satin in the foreground, very close to the lens, softly out of focus, "
     "covering the entire frame except for a narrow gap through which only part of the pen is visible, softly out of "
     "focus. Keep the same light, colours and background."),
    # Family 2: packaging (mode 2 / mode 3)
    ("S03-tip-macro", ["S01", "pack"],
     "An extreme macro of the uncapped pen's tip in the same environment and light as img1: the ridged black ferrule "
     "and the fine pointed black felt tip, exactly as in img2, with one tiny glossy bead of jet-black liner at the "
     "very point, the polished rose-gold barrel curving away out of focus. Lighting is the same as in img1: " + RIG +
     " " + CAM100 + END),
    ("S04-barrel-macro", ["S01", "pack"],
     "Create an extreme macro-shot of the pen's barrel with the focal point on the white NOAK wordmark, a few clear "
     "water droplets beaded on the polished rose-gold metal, in the same environment setting as img1. Keep the "
     "printing exactly as in img2. Critical: Do not reposition the pen. Do not change the light."),
    # Family 3: zero-product sensory (mode 2)
    ("S05-stroke-water", ["S01"],
     "An extreme close-up, high-quality studio photograph of a single sharp jet-black eyeliner wing stroke on thick "
     "ivory cotton paper, its tail tapering to a hair-fine point. Three large clear water droplets sit on top of the "
     "stroke, magnifying the black line beneath them; the line stays perfectly crisp with no bleeding, feathering or "
     "grey haze. " + INK + "The pen is not visible. The shot is taken against the same background as img1. Lighting "
     "is the same as in img1: " + RIG + " " + CAM100 + END),
    ("S06-mist", ["S01"],
     "An extreme close-up, high-quality studio photograph of a fine cloud of water mist and tiny droplets suspended "
     "mid-air as if just sprayed, some droplets sharp, most soft and out of focus. Clearly liquid: round, "
     "transparent water droplets with tiny specular highlights and refracted background inside them; no dust, powder, "
     "glitter or sparkle, and no gold tint to the droplets. Nothing else in "
     "frame: no pen, no surface. The shot is taken against the same background as img1. Lighting is the same as in "
     "img1: " + RIG + " " + CAM100 + END),
    # Family 4: product physics (mode 2)
    ("S07-tilt-float", ["S01", "pack"],
     "An extreme-macro, high-quality studio product photograph of the same eyeliner pen, uncapped, suspended mid-air "
     "and shot from a low-angle Dutch tilt with the pen rotated about 20 degrees clockwise, the fine black tip "
     "pointing up; the cap floats just beside it, slightly apart. A few clear water droplets hang in the air around "
     "the pen. The printing is exactly as in img2. The shot is taken against the same background as img1 but the "
     "surface beneath is not visible. Lighting is the same as in img1: " + RIG + " Polished metal with soft gradient "
     "reflections and a warm rose-gold sheen, no blown-out hotspots. " + CAM65 + END),
    # Family 5: ritual, the hard action frame first (mode 2)
    ("S08-draw", ["model", "pack"],
     "An extreme close-up beauty photograph of the woman in img1, framed from her brow to her cheekbone, head tilted "
     "slightly back, her eye softly closed. " + SAME_FACE + "Her hand holds the uncapped pen from img2 like a pencil, "
     "fingers on the barrel, and the fine black tip glides along her upper lash line from the middle of the lid "
     "outward, drawing the wing: the line is half drawn, crisp and jet-black, stopping exactly at the tip. Bare lid "
     "beyond it. " + SKIN + "Natural short nails, visible knuckle creases. The pen's printing faces the camera, "
     "exactly as in img2. " + RIG + " " + CAM100 + END),
    # Family 5: payoff (mode 2)
    ("S10-mist-portrait", ["model"],
     "A chest-up beauty portrait of the woman in img1. " + SAME_FACE + "A fine mist of clear water droplets has just "
     "settled on her face: tiny droplets bead on her cheekbones, forehead and eyelids, one droplet runs down from the "
     "outer corner of her eye past the winged liner, and the jet-black wing stays perfectly crisp and sharp. She looks "
     "straight into the lens with a calm, assured gaze. " + SKIN + RIG + " " + CAM85 + END),
    ("S11-eye-macro", ["model"],
     "An extreme macro of the left eye of the woman in img1, from brow to upper cheek, eye open and looking just past "
     "the lens. " + SAME_FACE + "The sharp jet-black winged liner traces her upper lash line and flicks up into a "
     "fine pointed tail; a single clear water droplet rests on the lid just above the wing and the line beneath it "
     "stays razor-sharp. Real lashes, visible pores and fine vellus hair on the lid, natural brow hairs. " + RIG +
     " " + CAM100 + END),
]

C = [
    ("S09-hold", ["S08-draw"],
     "Reposition the hand so the pen's tip hovers just above the inner part of the upper lash line, not yet touching "
     "the skin, and no liner has been drawn yet: the lid is bare. Keep everything else exactly the same."),
]

jobs = []
for label, refs, prompt in {"A": A, "B": B, "C": C}[STAGE]:
    if ONLY and label not in ONLY:
        continue
    body = {"model": "nano-banana-pro", "aspect_ratio": "9:16", "resolution": "4k", "n": 1, "prompt": prompt}
    if refs:
        body["files"] = [f"{R}/{r}.jpg" if r in ("pack", "model") else f"{S}/{r}.png" for r in refs]
    jobs.append({"label": label, "kind": "image", "body": body})
json.dump(jobs, open(OUT, "w"), indent=1)
print(len(jobs), "jobs, est $%.2f" % (0.03 * len(jobs)))
