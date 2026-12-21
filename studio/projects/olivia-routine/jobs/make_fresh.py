"""Fresh anchors with model H: Muse Image 2 generates each scene from scratch, references are H's character sheet and portrait only (no Anna frames)."""
import json, os
S = os.environ["SCRATCH"] + "/olivia/"
REF = [S + "sheet/sheet_muse.png", S + "cast/r3_4.png"]
ID = ("A brand-new photograph of the woman in @image_1 (her six-view character sheet) and @image_2 (her portrait). The references give her identity only: same soft oval face, large dark brown eyes, natural dark brows of medium thickness, exactly as in the sheet, straight nose with a rounded tip, natural rose lips, faint freckles, near-black wavy hair, small gold hoops. "
      "She is a 25-year-old Indian woman with fair, light golden skin, the same on face, neck, chest, arms, hands and legs; never tanned, bronzed or orange. ")
BED = ("Setting: a calm bedroom, cream limewash plaster wall, low cane-webbed headboard in pale oak, white cotton bedding, a small oak side table with dried flowers in a glass vase, late-morning sun through an unseen window throwing one soft window-pane pattern on the wall. ")
BATH = ("Setting: a small bathroom with sage-green glossy square tiles, a white basin and brass tap, a round mirror edge, soft diffused daylight from a window on the left. ")
ROBE = "She wears a soft apricot-peach satin wrap robe (light orange-peach, not pink), modestly closed, and a wide white padded terry headband with her hair loosely tied back and two loose strands in front. "
END = ("Shot on a phone by a creator, vertical 9:16, natural phone-lens perspective, neutral white balance, true-to-life contrast, slight sensor noise. Real skin: visible pores, fine vellus hair, freckles, small unevenness, natural oil sheen; no smoothing, no beauty filter, no visible make-up. Hands with five fingers and natural short nails. One single full-frame photograph. No text, captions, logos, products or watermarks.")
J = {"n1": BED + "She sits cross-legged on the bed facing the camera, a chunky cream knitted cushion on her lap, wearing an oversized white cotton shirt and beige linen trousers, hair down. Seen from the knees up with clear wall above her head. She talks to the camera mid-sentence, friendly and animated, one hand raised in an open gesture.",
     "n2": BED + ROBE + "Arm's-length selfie framing, waist-up, face in the upper middle. One open palm raised beside her at shoulder height, soft closed-mouth smile into the lens.",
     "n3": BATH + ROBE + "Waist-up, seen as if from the mirror's position. Damp fresh face, both hands lifted near her cheeks about to wash, playful look into the lens.",
     "n4": BED + ROBE + "Tight close-up of her face filling most of the frame, three-quarter angle, window light grazing one cheek, relaxed closed-mouth smile, eyes to the lens."}
json.dump([{"label": k, "kind": "image", "body": {"model": "muse-image-2", "prompt": ID + p + " " + END, "aspect_ratio": "9:16", "resolution": "2k", "n": 1, "files": REF}} for k, p in J.items()], open(S + "fresh.json", "w"), indent=1)

# Products generated in the shot from the start (@image_3 = the real packshot).
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_frames.py")).read().split("END = ")[0])
PEND = END.replace("No text, captions, logos, products or watermarks.", "No captions or watermarks, and no text or products other than the one pack.")
def prod(k, n, scene):
    return {"label": k, "kind": "image", "body": {"model": "muse-image-2", "aspect_ratio": "9:16", "resolution": "2k", "n": 1, "files": REF + [S + "prod/" + P[n][0]],
        "prompt": ID + scene.format(P[n][1].format(n=3)) + " STRICT PRODUCT SCALE LOCK: the pack keeps its true size against her hand and face. Reproduce the pack and its whole label exactly as in @image_3, sharp, upright and readable; fingers never cover the Olivia logo. " + PEND}}
json.dump([prod("t3", 3, BED + ROBE + "Waist-up. One hand holds up {0}, beside her face at cheek height, label to camera; her eyes are closed in a delighted scrunchy smile."),
           prod("t1", 1, BATH + ROBE + "Waist-up. One hand holds up {0}, beside her face at cheek height, label to camera; she smiles into the lens."),
           prod("t2", 2, BED + ROBE + "Chest-up. One hand holds up {0}, beside her chin, label to camera; she smiles into the lens."),
           prod("t4", 4, BED + ROBE + "Chest-up. One hand holds up {0}, beside her cheek, label to camera; she smiles into the lens.")], open(S + "fresh_prod.json", "w"), indent=1)
