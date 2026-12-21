"""Writes clips.json: Muse Video 2 jobs. Talking shots use reference mode (frame + Anna's voice line) so the lips follow
the recorded voiceover; everything else is a silent 4 s (model minimum) start-frame clip."""
import json, os
G = " Real handheld creator video, 24 fps, natural continuous motion, light held constant. Product packs, labels and logos stay sharp, unchanged and at constant size. Her face keeps its exact identity; correct hands; natural skin texture. No new text, no extra objects, no flicker, no morphing."
def s(label, win, prompt, img=None):
    return {"label": label, "edit_window": win, "kind": "video", "body": {"model": "muse-video-2", "duration": 4, "resolution": "720p", "aspect_ratio": "adaptive", "generate_audio": False, "prompt": "Animate from the start frame. " + prompt + G, "start_image": {"file": img or f"$SCRATCH/olivia/edits/{label}.png"}}}
def t(label, dur, win, audio, prompt):
    return {"label": label, "edit_window": win, "kind": "video", "body": {"model": "muse-video-2", "duration": dur, "resolution": "720p", "aspect_ratio": "9:16", "generate_audio": True, "prompt": f"One continuous locked-off shot that opens exactly on @Image 1: same woman, same room, same framing. She speaks to the camera with perfect lip sync to @Audio 1, saying exactly those words in that voice and timing, starting at once. " + prompt + " No music, no other voices, only her voice." + G, "reference_images": [{"file": f"$SCRATCH/olivia/edits/{label}.png"}], "reference_audios": [{"file": f"$SCRATCH/olivia/audio/{audio}.mp3"}]}}
J = [
 t("a1", 5, "use all of line 1 (4.4 s of speech)", "la1", "Exasperated and funny: eyebrows up, eyes flicking to the products around her, small head shake. The six arms wave their products gently, insistently, staying at the frame edges."),
 t("a2", 7, "use lines 2+3 (about 6 s of speech)", "la2", "Bright and friendly, free hand gesturing: she shows four fingers on the word 'four', nods, and ends with a quick excited grin on 'let's go'."),
 s("b", "0.2-2.3 s", "She takes a long cheeky sip through the straw, cheeks drawing in, eyes sliding to the camera, one eyebrow lifting."),
 s("c", "0.2-1.8 s", "She laughs with her whole body, head rolling back, then looks at herself in the hand mirror and laughs again.", "$SCRATCH/olivia/soul/s7.png"),
 s("d", "0.3-1.2 s", "She pushes the headband back into place with both hands, scrunches her face, then opens her eyes to the camera with a small smile."),
 s("e", "0.2-2.8 s", "She peeks into the pouch, then looks up in amazement at the empty space above her head, eyes tracking left to right, mouth open in delight."),
 s("e2", "0.1-1.1 s", "She thrusts the tube a little higher with a proud little shimmy and a smirk."),
 s("f1", "0.3-1.4 s", "A thin glossy stream of clear gel falls from the tube into her palm while she lowers her eyes to it, lips in an 'ooh'."),
 s("f2", "0.3-1.3 s", "The fingers squeeze the tube; a ribbon of clear gel folds onto the fingertips and pools glossily. Slow push-in."),
 s("f3", "0.4-1.4 s", "She rubs the foam over her cheeks in quick little circles, scrunching her face and grinning."),
 s("f4", "0.3-1.2 s", "Her fingertips glide the foam over her cheeks in slow circles; she opens her smile to the lens."),
 s("f5", "0.4-1.3 s", "She brushes her teeth fast and comically, shoulders bouncing, nose scrunched."),
 s("f6", "0.2-1.5 s", "She dabs her jaw with the towel, turns her face to the camera over her shoulder and smiles, fresh and satisfied."),
 s("g1", "0.2-1.5 s", "She brings the bottle a touch closer to the lens and tilts it so the glass catches the light; her face stays soft behind and smiles."),
 s("g2", "0.3-1.3 s", "She presses the drop from the dropper onto her cheekbone; it trails down slightly; she smirks at the camera."),
 s("g3", "0.4-1.5 s", "She presses her palms softly into her cheeks, breathes in, shoulders dropping, and opens her eyes with a calm smile."),
 s("g4", "0.3-1.3 s", "She pats her neck lightly with the back of her fingers and mouths a small delighted 'ooh' at the camera."),
 s("h1", "0.3-1.5 s", "She wiggles the tube beside her face, eyes opening with a delighted smile."),
 s("h2", "0.3-1.4 s", "She slides the tube sideways off her eye, revealing it, and winks."),
 s("h3", "0.2-1.8 s", "She touches the pink cream swipe with one fingertip and starts to blend it upward along her cheekbone; it melts to a pearly sheen."),
 s("h4", "0.2-1.4 s", "She sweeps her fingertips up over both cheekbones, blending, eyes sliding to the camera."),
 s("h5", "0.3-1.7 s", "She turns her face slowly through the window light; the pearly highlight glides along her cheekbone; she looks into the lens and smiles."),
 s("i1", "0.3-1.4 s", "She pulls the cord; the blind rises and golden sunlight sweeps up over her face; she squints and laughs."),
 s("i2", "0.3-1.5 s", "She flicks the orange cap open with her thumb, breathes in the sun, then looks down at the tube smiling."),
 s("i3", "0.3-1.5 s", "She pushes the tube a few centimetres toward the lens and tilts it so sunlight slides across the label; her face stays soft behind."),
 s("i4", "0.3-1.5 s", "The tube glides along two fingers laying an even line of white cream from base to fingertip."),
 s("i5", "0.3-1.6 s", "Her two fingers pat and blend the last trace of sunscreen into her cheek until it disappears; she looks into the lens and smiles."),
 t("j", 7, "use the full line (about 5.7 s of speech), under the end card for the last words", "lj", "Warm and confident; on 'actually works' she gestures with open hands at the four products on the tray in front of her, never touching them, then leans in with an inviting smile for the last sentence."),
]
json.dump(J, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips.json"), "w"), indent=1); print(len(J))
