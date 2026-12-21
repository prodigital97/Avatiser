"""All 28 reel frames with model H, each generated from scratch on Muse Image 2.
References: @image_1 H's character sheet, @image_2 H's portrait, then the real packshots. No Anna frames. Writes shots.json."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
S = "$SCRATCH/olivia/"
REF = [S + "sheet/sheet_muse.png", S + "cast/r3_4.png"]
exec(open(os.path.join(HERE, "make_frames.py")).read().split("END = ")[0])  # P: pack descriptions
ID = ("A brand-new photograph of the woman in @image_1 (her six-view character sheet) and @image_2 (her portrait). The references give her identity only: same soft oval face, large dark brown eyes, natural dark brows of medium thickness, straight nose with a rounded tip, natural rose lips, faint freckles, near-black wavy hair, small gold hoops. "
      "She is a 25-year-old Indian woman with fair, light golden skin, the same on face, neck, chest, arms, hands and legs; never tanned, bronzed or orange. ")
HANDS = "The hands belong to the woman in @image_1 and @image_2: a 25-year-old Indian woman with fair, light golden skin, slim fingers, short natural nails, visible knuckle creases. Her face is not in the shot. "
BED = ("Setting: a calm bedroom, cream limewash plaster wall, low cane-webbed headboard in pale oak, white cotton bedding, a small oak side table on the right with dried flowers in a glass vase, late-morning sun throwing one soft window-pane pattern on the wall to the right of her. ")
BATH = ("Setting: a small bathroom with sage-green glossy square tiles, a white basin with a brass tap, the edge of a round brass mirror on the right, soft diffused daylight from a white-framed window on the left. ")
SUN = ("Setting: the same bedroom with the cream linen blind lowered, so the room is dim and warm-brown, and one hard golden beam of low sun cuts across her; deep soft shadows elsewhere. ")
ROBE = "She wears a soft apricot-peach satin wrap robe (light orange-peach, not pink), modestly closed, and a wide white padded terry headband, hair down behind her shoulders with two loose strands in front. "
SHIRT = "She sits cross-legged on the bed with a chunky cream knitted cushion on her lap, wearing an oversized white cotton shirt and beige linen trousers, hair down, no headband. "
def j(label, setting, prompt, prods=(), hands=False):
    files = [] if hands else list(REF)
    if hands: files = [REF[0], REF[1]]
    packs = []
    for p in prods:
        files.append(S + "prod/" + P[p][0]); packs.append(P[p][1].format(n=len(files)))
    t = (HANDS if hands else ID) + setting + (prompt.format(*packs) if packs else prompt)
    if packs: t += " STRICT PRODUCT SCALE LOCK: every pack keeps its true size against her hand and face. Reproduce each pack and its whole label exactly as in its photo, sharp, upright and readable; fingers never cover the Olivia logo."
    t += (" Shot on a phone by a creator, vertical 9:16, natural phone-lens perspective, neutral white balance, slight sensor noise. Real skin: visible pores, fine vellus hair, small unevenness, natural oil sheen; no smoothing, no beauty filter, no visible make-up. Hands with five fingers and short natural nails. One single full-frame photograph, no collage. No captions or watermarks, "
          + ("no other text and no other products." if packs else "no text, logos or branded products."))
    return {"label": label, "kind": "image", "body": {"model": "muse-image-2", "aspect_ratio": "9:16", "resolution": "2k", "n": 1, "files": files, "prompt": t}}
J = [
 j("a1", BED, SHIRT + "Seen from the lap up, clear wall above her head. She holds {0} upright in one hand just below her chin like a tiny microphone, mid-sentence, with an overwhelmed, wide-eyed exasperated look at the camera. Six other people's bare forearms reach in from the left and right edges, three on each side at different heights around her head and shoulders, each hand holding out a different plain unbranded skincare item: a yellow tube, a red dropper bottle, a gold jar, a mint jar, a white pump bottle, a lilac bottle, all blank with no labels. The arms frame her and never touch or cover her.", [3]),
 j("a2", BED, SHIRT + "Framed waist-up, her face in the upper-middle. She holds {0} upright in one hand just below her chin like a tiny microphone and talks to the camera, bright, friendly and animated, her other hand raised in an open gesture.", [3]),
 j("b", BED, "She stands beside the bed turned side-on, waist-up, in a soft apricot-peach satin wrap robe, hair down, no headband. She sips through a straw from a large plain matte turquoise insulated tumbler with a handle, held up with both hands, eyes glancing sideways at the camera with a cheeky look."),
 j("c", BED, "She sits on the bed, chest-up on the right half of the frame, in a soft apricot-peach satin wrap robe tied neatly and high at the neck, both shoulders fully covered, hair down, no headband. She holds a small round brass-framed hand mirror by its handle up in front of her at face height, seen from its side, and looks into it, laughing with her whole face, eyes creased. The left half of the frame is plain wall."),
 j("d", BED, ROBE + "Chest-up. Both hands are up at the sides of the headband pushing it into place, eyes closed, chin slightly turned, soft amused smile."),
 j("e", BED, ROBE + "She sits cross-legged on the bed, wearing cream cotton lounge trousers covering her legs under the robe, an open cream cotton drawstring pouch printed with small white daisies on her lap, her hands holding it open. She looks straight up at the empty space above her head with an amazed open-mouth smile. Her head is just below the middle of the frame; the whole upper 40% of the frame is empty plain wall."),
 j("e2", BED, ROBE + "She sits cross-legged on the bed, wearing cream cotton lounge trousers covering her legs under the robe. One hand holds an open cream cotton drawstring pouch printed with small white daisies on her lap; the other arm is raised straight up, triumphantly holding up {0}, label to camera, above head height. Proud closed-mouth smirk at the camera.", [1]),
 j("f1", BATH, ROBE + "Waist-up. She raises one hand to forehead height holding {0}, tipped so its flip cap is at the bottom and open, squeezing a thin stream of clear gel down into her other open palm at chest height. She watches it with lips pursed in a playful 'ooh'.", [1]),
 j("f2", BATH, "Extreme close-up of two hands only, sage-green tiles a soft blur. One hand holds {0} upright with its open flip cap at the bottom, the daisy label large and facing the camera, a glossy ribbon of clear gel falling onto the fingers of the other open palm.", [1], hands=True),
 j("f3", BATH, ROBE + "Waist-up. She massages a light white foamy lather over both cheeks with her fingertips, eyes squeezed shut, big playful grin."),
 j("f4", BATH, ROBE + "Tight close-up of her face, tiles blurred behind. Thin white cleansing lather over her cheeks, forehead and chin, eyes and lips clear of foam, fingertips of both hands on her cheeks. She looks into the lens with a happy closed-mouth smile."),
 j("f5", BATH, ROBE + "Waist-up, slightly further back. She brushes her teeth with a plain white toothbrush, grinning around it, a little white foam at the corner of her mouth, brows raised high, eyes wide and playful, one shoulder raised, pulling a silly happy face at the mirror."),
 j("f6", BATH, ROBE + "Chest-up, body turned side-on, looking back over her shoulder into the lens with a fresh satisfied smile, clean damp face, holding a small folded white towel at chest height."),
 j("g1", BED, ROBE + "She holds {0} upright close to the lens in the lower-middle of the frame, label sharp and large, her other open palm presented underneath it; her smiling face is softly out of focus behind at the upper middle.", [2]),
 j("g2", BED, ROBE + "Tight close-up. She holds the bottle's glass dropper (white rubber bulb, silver collar) beside her cheekbone, well below the eye, a single clear drop at its tip, and with the other hand holds the open bottle low in the frame near her collarbone: {0}, here without its dropper. She looks at the camera with a sly pout.", [2]),
 j("g3", BED, ROBE + "Chest-up. She presses both flat palms gently onto her cheeks, eyes closed, blissful calm smile, dewy skin."),
 j("g4", BED, ROBE + "Close-up, three-quarter view. She pats her neck under the jaw with the back of her fingers and looks at the camera with lips parted in a small delighted 'ooh', dewy fresh skin."),
 j("h1", BED, ROBE + "Waist-up. One hand holds up {0}, beside her face at cheek height, label to camera; her eyes are closed in a delighted scrunchy smile.", [3]),
 j("h2", BED, ROBE + "Close-up of her face. She holds {0} diagonally in front of one eye, covering that eye, label to camera, and smiles at the lens with the other eye.", [3]),
 j("h3", BED, ROBE + "Tight close-up, her face filling most of the frame, turned slightly three-quarter. A small swipe of pearly pale-pink shimmering cream sits on her cheekbone, well below the eye. Her eyes look straight into the lens, with a confident small smile. The robe is light apricot orange-peach."),
 j("h4", BED, ROBE + "Close-up. She blends cream over both cheekbones with the fingertips of both hands, sweeping upward, eyes glancing sideways, lips in a playful 'ooh'. Her cheekbones have a soft pearly pink sheen."),
 j("h5", BED, ROBE + "Very tight close-up of her face turned three-quarter toward the window light, her fingertips resting at her jaw. Her cheekbones catch the light with a luminous natural pearly glow. Dreamy confident look into the lens."),
 j("i1", SUN, ROBE + "She stands side-on at the window, seen from the hips up, one arm raised pulling the cord of the linen blind so that sunlight floods onto her face; eyes squinting, big happy smile."),
 j("i2", SUN, ROBE + "Waist-up. Chin lifted, eyes closed, smiling into the sun, she holds {0} at chest height in the sunbeam with both hands, label to camera, thumb on its orange cap.", [4]),
 j("i3", SUN, ROBE + "Chest-up. In the lower-middle of the frame, close to the lens, her hand holds {0} large and sharp, tilted slightly, brightly lit by the sun, label to camera, her sleeve covering her forearm. Behind it her smiling face is softly out of focus. Only her head, shoulders and that one hand are in the frame; no legs.", [4]),
 j("i4", SUN, "Extreme close-up of two hands only, dark warm blurred background with a hint of apricot satin sleeve. One hand holds {0} with its orange flip cap open at the bottom, SPF 50 badge visible, squeezing a line of smooth white cream along the index and middle fingers of the other hand.", [4], hands=True),
 j("i5", SUN, ROBE + "Extreme close-up of the side of her face: cheek, eye and the corner of her smile fill the frame in the sunbeam, white headband at the edge. Healthy hydrated skin; her two fingers finish blending the last sheer trace of white sunscreen into her cheek. Her eye looks into the lens."),
 j("j", BED, ROBE + "She lies on her front on the bed facing the camera, propped on her forearms, chest-up behind a low black tray in the foreground. On the tray four products stand upright in a neat row, evenly spaced, labels facing the camera, from left to right: {0}; {1}; {2}; {3}. All four stand on the same line with soft contact shadows and true relative heights (face wash tallest, serum shortest), nothing else on the tray. Her face is clear above them; she is mid-sentence with a warm smile.", [1, 2, 3, 4]),
]
json.dump(J, open(os.path.join(HERE, "shots.json"), "w"), indent=1)
T = json.loads(json.dumps(J).replace("$SCRATCH", os.environ["SCRATCH"]))
json.dump(T, open(os.environ["SCRATCH"] + "/olivia/shots_run.json", "w")); print(len(J))
