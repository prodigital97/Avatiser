"""Seedream 5.5 pass: put model H, her outfit and the real Olivia packs into the Soul 2.0 base photos, keeping their light. Usage: SCRATCH=<dir> make_swap.py OUT.json label,label,..."""
import json, os, sys
S = os.environ["SCRATCH"] + "/olivia/"; here = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(here, "../model/")
exec(open(os.path.join(here, "make_frames.py")).read().split("END = ")[0])  # P: pack descriptions
ROBE = "the peach satin wrap robe from @image_2, modestly closed"; BAND = " and the plain flat white towelling headband from @image_2 (a band, not a towel)"
def edit(label, sheet, outfit, does, packs=(), fix=""):
    files = [S + f"base/{label}.png", os.path.abspath(M + sheet), os.path.abspath(M + "H_portrait.jpg")]; t = ""
    for p in packs: files.append(S + "prod/" + P[p][0]); t += f" The pack is {P[p][1].format(n=len(files))}. Copy its shape, colours and whole label exactly from its photo, sharp, upright and readable; no other pack or label in the picture."
    if packs: t = " Replace the unbranded cosmetic pack in @image_1 with the real product, held in the same hand at the same place and angle, lit by the same light." + t + " STRICT PRODUCT SCALE LOCK: true size against her hand and face; fingers never cover the Olivia logo."
    pr = ("Edit @image_1. Recast the woman: replace her whole head, face, hair and skin with the woman in @image_2 (character sheet, six views) and @image_3 (portrait). The result must be unmistakably the woman of @image_2, with HER face shape, eyes, brows, nose, lips, chin and hairline; nothing of the original woman's features may remain. Her skin is fair and light with a neutral undertone, the same on face, neck, chest, arms and hands, with the visible pores, light redness and small marks of @image_2. "
          f"She wears {outfit}. {does}{t} "
          "KEEP FROM @image_1 WITHOUT CHANGE: the light, its direction, colour, contrast, highlights and shadows, the exposure, the camera angle, framing, lens look, blur, phone noise, pose, hands and the room. The new face and clothes are lit by that same light. Do not brighten, clean up, sharpen or beautify the photo; it must still look like an unedited iPhone picture. " + fix + " Hands have five fingers. No text except the product label.")
    return {"label": label, "kind": "image", "body": {"model": "seedream-5.5", "prompt": pr, "aspect_ratio": "9:16", "resolution": "2k", "n": 1, "files": files}}
J = [
 edit("06_squeeze", "H_sheet_robe.jpg", ROBE + BAND, "She holds the tube upside down beside her cheek and squeezes a little clear gel into her other open palm, with a playful curious look.", [1], "Remove the towel wrapped on her head and the brass bar behind it: she only wears the flat headband, hair loose behind."),
 edit("08_serum", "H_sheet_robe.jpg", ROBE + BAND, "She holds the bottle up beside her cheek and smiles, talking to the camera.", [2], "Change the painting on the wall to a faded street scene with no people."),
 edit("10_cream", "H_sheet_robe.jpg", ROBE + BAND, "The small dollop on her cheekbone stays: pale pink lotion with soft peaks, clearly a cream, not a sticker. Her fingertips are about to touch it, closed-mouth smile, eyes to the camera.", (), "The robe fabric is clean smooth satin without spots."),
]
want = sys.argv[2].split(",") if len(sys.argv) > 2 else [j["label"] for j in J]
json.dump([j for j in J if j["label"] in want], open(sys.argv[1], "w"), indent=1)
