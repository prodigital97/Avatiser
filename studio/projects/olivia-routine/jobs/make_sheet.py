"""Character sheet for casting pick H, plus scene-swap realism tests. Same prompts on two models. Writes sheet.json."""
import json, os
S = os.environ["SCRATCH"] + "/olivia/"
H = S + "cast/r3_4.png"
WHO = ("a 25-year-old Indian woman: fair skin with a warm golden undertone, soft oval face with full cheeks and a rounded chin, "
       "large dark brown almond eyes, full dark natural brows with fine visible hairs, straight nose with a softly rounded tip, "
       "full rose-brown lips, faint freckles on the nose and cheeks, long wavy near-black hair parted in the centre, small gold hoop earrings")
SKIN = " Unretouched skin with visible pores, fine vellus hair, faint freckles and slight unevenness; no smoothing, no beauty filter, no added make-up. No text, letters, logos or watermarks."
sheet = (f"Character reference sheet of the exact woman in @image_1, {WHO}. Copy her identity exactly from @image_1. "
         "One landscape image on a plain pale-grey studio background, soft even daylight, six separate photographs of the same woman in a clean 3-by-2 grid with thin white gaps, all head-and-shoulders at the same scale, same plain white round-neck top. "
         "Top row: 1) front view, neutral face, mouth closed; 2) three-quarter view turned to her left, neutral; 3) full side profile facing left, neutral. "
         "Bottom row: 4) front view with the same open smile as @image_1; 5) three-quarter view turned to her right, soft closed-mouth smile; 6) front view, hair tied back under a wide white padded headband, eyes closed, calm. "
         "Identical face shape, brows, eyes, nose, lips, freckles, hairline and skin tone in all six." + SKIN)
swap = ("Photograph @image_1 re-cast: replace the woman in @image_1 with the woman in @image_2, " + WHO + ". Her face, bone structure, brows, eye colour, skin tone and hair come only from @image_2; nothing of the original woman's face remains. "
        "Her neck, hands and arms match the same fair warm skin. Keep everything else in @image_1 unchanged: the room, clothes, headband if worn, pose, framing, camera distance and warm window light. {x} "
        "Real creator-shot phone video still, vertical 9:16, natural hands with five fingers." + SKIN)
T = {"sheet": ([H], sheet, "16:9"),
     "s1": ([S + "soul/s1.png", H], swap.format(x="She smiles naturally at the camera."), "9:16"),
     "s2": ([S + "soul/s2.png", H], swap.format(x="Soft closed-mouth smile."), "9:16"),
     "s4": ([S + "soul/s4.png", H], swap.format(x="Relaxed closed-mouth smile, dark brown eyes."), "9:16")}
jobs = [{"label": f"{k}_{t}", "kind": "image", "body": {"model": m, "prompt": p, "aspect_ratio": ar, "resolution": "2k", "n": 1, "files": f}}
        for t, m in (("muse", "muse-image-2"), ("nano", "nano-banana-2.1")) for k, (f, p, ar) in T.items()]
json.dump(jobs, open(S + "sheet.json", "w"), indent=1)

# Round 2: Muse with its own sheet as identity reference, plus a skin-tone lock. "p_" jobs test label copying from the packshots.
TONE = (" SKIN TONE LOCK: match the fair, light golden skin and natural soft rose lips of @image_2 and @image_3. The window light is warm but lands on fair skin, so face, neck, chest, hands and legs all read light and creamy, never tanned, bronzed or orange. Lips keep the natural size and rose colour of @image_2, no lipstick. Neutral white balance.")
SW = swap.replace("the woman in @image_2,", "the woman shown in @image_2 (six-view character sheet) and @image_3 (her portrait),").replace("come only from @image_2", "come only from @image_2 and @image_3")
SH = S + "sheet/sheet_muse.png"
J2 = []
for k, x in (("s1", "She smiles naturally at the camera. Hair falls to mid-chest."), ("s2", "Soft closed-mouth smile. Under the headband her hair is loosely tied back, two loose strands in front."), ("s4", "Relaxed closed-mouth smile, dark brown eyes. Hair tied back under the headband.")):
    J2.append((f"{k}_v2", "muse-image-2", [S + f"soul/{k}.png", SH, H], SW.format(x=x) + TONE))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_frames.py")).read().split("END = ")[0])
for m, t in (("muse-image-2", "muse"), ("nano-banana-2.1", "nano")):
    for n, pose in ((3, "Waist-up. She holds {0} upright beside her face at cheek height, label to camera, eyes closed in a delighted scrunchy smile."), (1, "Waist-up. She holds {0} upright beside her face at cheek height, label to camera, and smiles at the lens.")):
        J2.append((f"p{n}_{t}", m, [S + "sheet/s2_v2.png", S + f"prod/{P[n][0]}"],
          "Same woman, bedroom, robe, headband and light as @image_1: identical face, fair skin tone and hair. " + pose.format(P[n][1].format(n=2)) +
          " STRICT PRODUCT SCALE LOCK: the pack keeps its true size against her hand and face. Copy the label exactly from its photo, sharp and readable; fingers never cover the Olivia logo. Real creator-shot phone video still, vertical 9:16, hands with five fingers." + SKIN.replace("No text, letters, logos or watermarks.", "No other text, logos or products.")))
json.dump([{"label": l, "kind": "image", "body": {"model": m, "prompt": p, "aspect_ratio": "9:16", "resolution": "2k", "n": 1, "files": f}} for l, m, f, p in J2], open(S + "sheet2.json", "w"), indent=1)
