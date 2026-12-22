"""Version 2 jobs: python3 make_v2.py WORK_DIR OUT_DIR -> photo01.json, clips.json, talk01.json (Muse Video 2, Seedream 5.5 for the photo)."""
import json, os, sys
S, D = os.path.abspath(sys.argv[1]) + "/", sys.argv[2] + "/"
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../model/")
REAL = (" Filmed on a phone in one continuous take, tiny natural hand-held sway, natural blinks, visible pores and skin texture kept, window light constant. "
        "Her face, clothes, hair and room stay exactly as in the photo. No music, no on-screen text, no cuts, no zoom, no morphing, correct hands.")
PACK = " The product keeps its size, shape and sharp label."
LIPS = (" Lips press fully together on every m, b and p, lower lip touches the teeth on f and v, lips round on o and oo; mouth closed once the line ends.")
VOICE = "She speaks to the camera in a warm, bright young Indian woman's voice with a natural urban Indian English accent, close and dry, starting at once and saying only: "

def silent(label, img, sec, window, does):
    return {"label": label, "edit_window": window, "kind": "video", "body": dict(model="muse-video-2", duration=sec, resolution="720p", aspect_ratio="adaptive",
            generate_audio=False, start_image={"file": S + img}, prompt="Animate from the start frame. " + does + REAL)}
def talk(label, img, sec, window, line, act):
    return {"label": label, "edit_window": window, "kind": "video", "body": dict(model="muse-video-2", duration=sec, resolution="720p", aspect_ratio="9:16",
            generate_audio=True, reference_images=[{"file": S + img}], prompt=f'The shot opens on @Image 1 and keeps its framing. {VOICE}"{line}" {act}{LIPS}{PACK}{REAL}')}

CLIPS = [
 silent("s03", "swap3/03_sip.png", 4, "0.2-3.6 s", "She takes a long cheeky sip through the straw, cheeks drawing in a little, her eyes slide to the camera, one eyebrow lifts; then she lowers the tumbler slightly and gives a small closed-mouth amused smile."),
 silent("s04", "swap3/04_band.png", 4, "0.3-1.4 s", "She pushes the white headband back into place with both hands, gives a playful little shimmy and turns her eyes to the camera with a smile."),
 silent("s05", "swap3/05_pouch.png", 4, "0.2-3.2 s", "She keeps looking up at the empty wall above her head, her eyes travel slowly from left to right as if following something, her delighted open smile grows; her hands stay in the pouch. The wall above her stays empty."),
 silent("s07", "swap2/07_lather.png", 4, "0.3-2.6 s", "She massages the white foam over both cheeks in small circles with her fingertips, laughing, nose scrunching once. The foam stays light and bubbly."),
 silent("s08", "swap2/08_serum.png", 4, "0.3-2.4 s", "She holds the serum bottle beside her cheek and tilts it gently so the glass catches the light, smiling warmly with lips closed, then nods once." + PACK),
 silent("s09", "swap3/09_press.png", 4, "0.3-2.0 s", "She presses both palms softly into her cheeks, closes her eyes for a moment as she breathes in, then opens them with a calm happy smile."),
 silent("s10", "swap2/10_cream.png", 6, "0.2-6.0 s: two beats, blend then show the glow (voice line is 6 s)", "First her fingertips blend the pale pink cream upward along her cheekbone in soft strokes until it melts into the skin. Then she lowers her hand and turns her face slowly through the light; a soft pearly sheen shows on her cheekbone, and she smiles into the lens with lips closed."),
 silent("s11", "swap3/11_sun.png", 5, "0.2-4.9 s (voice line is 4.6 s)", "She lifts the sunscreen tube a few centimetres and tilts it gently so sunlight slides across the label, then rests it near her chin and smiles into the sun, eyes narrowing happily." + PACK),
 talk("t02b", "fix/02_talk.png", 4, "0-1.4 s", "So, let's go!", "She is excited and playful: quick lift of both eyebrows, a small bounce, a big smile on 'go'. After the line she just smiles."),
 talk("t12", "swap2/12_table.png", 6, "0-4.3 s, then under the end card", "Simple skincare that actually works. Visit Olivia at Vadodara twenty twenty-seven!", "She lifts her chin slightly off her hands so her jaw moves freely, warm and confident, bright smile, a small nod on 'works' and an inviting look on 'visit Olivia'. The four products on the tray do not move."),
]
TALK01 = [talk("t01", "v2/01_hands.png", 5, "0-4.55 s", "Twenty twenty-seven is the year we finally stop overcomplicating skincare.", "Amused and determined, like telling a friend enough is enough: eyebrows up, eyes flick once to the products around her, a small head shake on 'finally stop', a grin on 'skincare'. The other hands wave their products gently and stay at the frame edges.")]
PHOTO = [{"label": "01_hands", "kind": "image", "body": {"model": "seedream-5.5", "aspect_ratio": "9:16", "resolution": "2k",
 "files": [S + "fix/02_talk.png", M + "H_portrait.jpg", M + "H_sheet_blouse.jpg"], "prompt":
 "Edit @image_1. Add five hands of other people reaching in from the edges of the picture towards her: two from the left, two from the right, one from the top right corner, each on a natural forearm that leaves the frame. "
 "Each holds one ordinary cosmetic without any brand, logo or lettering: a white pump bottle, a frosted glass jar, a pink squeeze tube, an amber dropper bottle, a beige compact. They crowd around her head and shoulders but never cover her face, hair parting or the black tube. "
 "The hands have different skin tones, real skin texture, five fingers each, correct grips, slight motion softness because they are close to the lens, and the same window light and shadows as the room. "
 "Her expression changes to amused and slightly overwhelmed: eyebrows raised, eyes to the camera, lips parted in a talking half-smile; no frown, not sad. "
 "Everything else stays exactly as in @image_1: her identity (the woman of @image_2 and @image_3, same jaw, brows, eyes, nose, lips), hair, white blouse, her own hand with the black tube and its label, room, cushion, framing, natural side window light and phone-camera look. Real phone photo, unretouched."}}]
for n, j in (("clips", CLIPS), ("talk01", TALK01), ("photo01", PHOTO)): json.dump(j, open(D + n + ".json", "w"), indent=1)
