#!/usr/bin/env python3
"""NOAK Sketch Eyeliner, assets-to-video test: a 4-shot, 10 s commercial built in HappyWan reference mode straight from
the asset kit, with no per-scene stills. See studio/research/assets-to-video.md.

  python3 -I a2v.py KIT_DIR OUT_JOBS.json [--res 720p]
  python3 studio/tools/argo_run.py OUT_JOBS.json --estimate              # cost, no spend
  python3 studio/tools/argo_run.py OUT_JOBS.json OUT_DIR --only A1-hero --ledger studio/projects/noak-sketch-eyeliner/ledger.csv

KIT_DIR (built with studio/tools/a2v_prep.py; not in git):
  01-pen-capped.jpg    the real packshot, capped pen alone, keyed onto 18% grey
  02-pen-uncapped.jpg  the uncapped pen (tip and upper barrel) on grey
  03-label-macro.jpg   the real label close-up (SKETCH EYELINER) on grey
  04-tip-macro.jpg     the real felt tip close-up on grey
  05-model.jpg         the client's model photo (a synthetic face they generated, not a real person)
  06-satin-plate.jpg   the set plate: ivory satin over a warm ivory sweep, no product, no people

Shot list (9:16; every shot at HappyWan's 2 s minimum unless a two-beat action needs 3 s):
  A1-hero    2 s  edit window 0.3-1.8  capped pen on satin, slow push-in            refs 01 03 06
  A2-uncap   3 s  edit window 0.4-2.6  two beats: the cap lifts away, then the tip   refs 02 04 01 06
  A3-draw    3 s  edit window 0.5-2.8  two beats: tip meets the lash line, then the flick   refs 05 02 03
  A4-payoff  2 s  edit window 0.4-1.9  eyes open to the lens, the wing is crisp      refs 05 06
  M-all     10 s  the same four shots in one call with hard cuts at 2, 5 and 8 s (the alternative to compare)
Run A1-hero alone first and review it before anything else.
"""
import json, os, sys

KIT, OUT = sys.argv[1], sys.argv[2]
RES = sys.argv[sys.argv.index("--res") + 1] if "--res" in sys.argv else "720p"
F = {k: os.path.join(KIT, v) for k, v in {
    "capped": "01-pen-capped.jpg", "uncapped": "02-pen-uncapped.jpg", "label": "03-label-macro.jpg",
    "tip": "04-tip-macro.jpg", "model": "05-model.jpg", "plate": "06-satin-plate.jpg"}.items()}

OWNS = {
    "capped": "owns the product: the NOAK Sketch Eyeliner pen, capped, with its exact slim shape, polished champagne "
              "rose-gold barrel, two thin black bands, white NOAK wordmark and white loop logo near the cap top. "
              "IGNORE the flat grey background",
    "uncapped": "owns the same pen uncapped: the black ribbed grip and the fine black felt sketch tip, exactly as "
                "shown. IGNORE the grey background; the pen's full length is as in the capped reference",
    "label": "owns the exact label on the lower barrel: SKETCH EYELINER in white capitals reading bottom to top, "
             "beside a black stripe. IGNORE the grey background",
    "tip": "owns the exact felt tip shape and texture: a fine tapered black felt point with visible fibres. IGNORE "
           "the grey background",
    "model": "owns the woman: her face, bone structure, brows, eyes, skin tone, sleek centre-parted bun with loose "
             "strands, gold hoop earrings, flat gold chain and ivory silk shirt. IGNORE the white background and her "
             "pose",
    "plate": "owns the set and palette only: ivory silk satin in soft folds over a warm ivory-to-beige studio sweep. "
             "IGNORE its framing",
}
LOOK = ("Premium cosmetics commercial, 9:16, shot on a large-format cinema camera with cinema primes, crisp "
        "micro-contrast, fine natural film grain, no smoothing, no AI sheen. Light: a large soft overhead source and a "
        "tall strip softbox at frame left making soft gradients on the polished rose-gold metal and a thin warm rim; "
        "the light stays fixed. Palette: warm ivory, jet black and champagne rose-gold only. ")
PEN_LOCK = ("The pen is exactly as in its references, about 14 cm long and 1 cm wide, never resized, never duplicated, "
            "its white printing sharp, unchanged and readable whenever it faces camera. ")
FACE_LOCK = ("Her face is exactly as in her reference, unretouched skin with visible pores and fine vellus hair, natural "
             "nails, five fingers on each hand. The liner is a crisp matte jet-black line that never smears or feathers. ")
TAIL = ("One camera move per shot. No cuts inside a shot, no morphing, no new objects, no people other than those "
        "named, no text, captions, logos or watermarks other than the pen's own printing. No music, no voices.")


def locks(refs):
    pen = any(r in refs for r in ("capped", "uncapped", "label", "tip"))
    return "Continuity locks: " + (PEN_LOCK if pen else "") + (FACE_LOCK if "model" in refs else "") + TAIL


SHOTS = [
    ("A1-hero", 2, ["capped", "label", "plate"],
     "100mm macro on a slider, f/5.6. The capped pen stands upright, its NOAK wordmark and label facing camera, resting "
     "against a soft fold of the ivory satin, the warm sweep falling off behind. Opening frame: the whole pen is in "
     "frame, from the rounded top of the cap to its base, with clear ivory headroom above the cap. Camera: one slow "
     "push-in toward the barrel that ends with the cap top still in frame; a soft highlight travels down the "
     "rose-gold metal as the camera moves. The pen does not move. Only ivory satin below the pen, no dark surface."),
    ("A2-uncap", 3, ["uncapped", "tip", "capped", "plate"],
     "100mm macro, locked off, f/5.6, 120 fps slow motion, over the ivory satin. Beat 1, 0 to 1.2 seconds: the cap "
     "of the upright pen lifts straight up and out of frame on its own, as in a levitating product film, revealing "
     "the black ribbed grip and felt tip. Beat 2, 1.2 to 3 seconds: the tip holds in sharp focus, every fibre "
     "crisp, and a tiny glossy bead of black ink forms at the point and catches the light."),
    ("A3-draw", 3, ["model", "uncapped", "label"],
     "85mm macro close-up of her right eye and cheekbone, three-quarter profile, locked off, f/4. Her eye is gently "
     "closed. Beat 1, 0 to 1 second: her right hand brings the uncapped pen in, held like a pencil with the label "
     "side outward, and the felt tip touches the outer corner of her upper lash line. Beat 2, 1 to 3 seconds: one "
     "smooth, confident flick outward and up draws a sharp black wing; the tip stays on the lash line, never near "
     "the eye itself."),
    ("A4-payoff", 2, ["model", "plate"],
     "85mm close-up, locked off, f/2.8, warm ivory background. She is facing camera, eyes closed. She opens her eyes "
     "and looks straight into the lens with a calm, assured gaze and the faintest smile; crisp black winged liner "
     "on both eyes. A tiny natural blink-free hold. No product in frame."),
]


def manifest(refs):
    return "Reference manifest: " + " ".join(f"@Image {i} {OWNS[r]}." for i, r in enumerate(refs, 1)) + " "



jobs = []
for label, dur, refs, shot in SHOTS:
    jobs.append({"label": label, "kind": "video", "body": {
        "model": "happywan", "duration": dur, "resolution": RES, "aspect_ratio": "9:16", "generate_audio": False,
        "prompt": LOOK + manifest(refs) + "Shot: " + shot + " " + locks(refs),
        "reference_images": [{"file": F[r], "role": r} for r in refs]}})

# The alternative: all four shots in one call. Every reference is numbered once for the whole film.
ALL = ["capped", "uncapped", "label", "tip", "model", "plate"]
cuts = []; t = 0
for label, dur, refs, shot in SHOTS:
    cuts.append(f"[00:{t:02d}-00:{t + dur:02d}] {label.split('-')[1].upper()}: " + shot); t += dur
jobs.append({"label": "M-all", "kind": "video", "body": {
    "model": "happywan", "duration": t, "resolution": RES, "aspect_ratio": "9:16", "generate_audio": False,
    "prompt": LOOK + manifest(ALL) + "Four shots, hard cuts at 00:02, 00:05 and 00:08, no dissolves. "
              + " ".join(cuts) + " Prop routing: the pen is capped and upright in shot 1, uncapped in shots 2 and 3, "
              "and absent in shot 4. " + locks(ALL).replace("No cuts inside a shot, ", "No cuts other than the three listed, "),
    "reference_images": [{"file": F[r], "role": r} for r in ALL]}})

json.dump(jobs, open(OUT, "w"), indent=1)
print(f"{len(jobs)} jobs -> {OUT} ({RES})")
